"""MATERIA optional same-origin lead collector and staff console."""
import base64, asyncio, contextlib, datetime, hashlib, json, os, re, secrets, sqlite3, subprocess, time
from html import escape
from PIL.Image import DecompressionBombError as ImageError
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl

import httpx
from cryptography.hazmat.primitives.twofactor.totp import TOTP
from cryptography.hazmat.primitives.hashes import SHA1
from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import UploadFile
from starlette.exceptions import HTTPException
from starlette.responses import JSONResponse, HTMLResponse, Response, FileResponse, RedirectResponse
from starlette.routing import Route, Mount
from starlette.staticfiles import StaticFiles

MAX_FILE = 50 * 1024 * 1024
MAX_BODY = MAX_FILE + 128 * 1024
STATES = ('Новая','В работе','Смета отправлена','Договор','Отказ')
SITE = Path(__file__).resolve().parents[1] / 'site'
FIELDS = {'name':'Имя','city':'Город','contact':'Контакт','type':'Тип проекта','deadline':'Срок',
          'budget':'Бюджет','items':'Позиции','comment':'Комментарий','source':'Источник',
          'language':'Язык','page':'Страница','utm':'UTM','consent':'Согласие'}
SCHEMA = """
CREATE TABLE IF NOT EXISTS leads (
 number INTEGER PRIMARY KEY AUTOINCREMENT, client_id TEXT UNIQUE NOT NULL,
 created TEXT NOT NULL, status TEXT NOT NULL, details TEXT NOT NULL,
 attachment TEXT, notified INTEGER DEFAULT 0, retry_after INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS sessions (
 sid TEXT PRIMARY KEY, csrf TEXT, role TEXT, expires INTEGER);
CREATE TABLE IF NOT EXISTS limits (
 key TEXT PRIMARY KEY, attempts INTEGER, expiry INTEGER);
CREATE TABLE IF NOT EXISTS public_media (name TEXT PRIMARY KEY, bytes BLOB NOT NULL);
CREATE TABLE IF NOT EXISTS content (
 id INTEGER PRIMARY KEY, value TEXT NOT NULL);
"""

def error(text, status=400):
    return JSONResponse({'ok':False,'error':text}, status_code=status)

def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()

def form_field(frm, key, limit=120, required=False):
    value=frm.get(key,'')
    if not isinstance(value,str) or len(value)>limit or (required and not value.strip()) or '\0' in value:
        raise HTTPException(422,'Проверьте поле «'+FIELDS.get(key,key)+'».')
    return value.strip()

def parse_lead(frm):
    if frm.get('website') or frm.get('consent') not in ('true','1','on','yes'):
        raise HTTPException(422,'Подтвердите согласие на обработку данных.')
    data={key:form_field(frm,key,{'comment':4000,'source':2048,'page':2048,'utm':2048,'items':16384}.get(key,120),
                         key in ('name','city','contact')) for key in FIELDS}
    try:
        source=urlsplit(data['source'])
        data['page']=data['page'] or source.path
        if not data['utm']:
            tags={k:v for k,v in parse_qsl(source.query) if k.startswith('utm_')}
            data['utm']=json.dumps(tags,ensure_ascii=False) if tags else ''
    except ValueError:raise HTTPException(422,'Некорректный адрес источника.')
    phone = re.sub(r'[\s().-]','',data['contact'])
    if not (re.fullmatch(r'\+?[0-9]{5,15}',phone) or re.fullmatch(r'@[\w.\-]{1,119}',data['contact'])):
        raise HTTPException(422,'Укажите номер с кодом страны или @имя.')
    try:
        items=json.loads(data['items'] or '[]')
        if not isinstance(items,list) or len(items)>100 or not all(isinstance(x,str) and len(x)<=200 for x in items):
            raise ValueError
    except (ValueError,RecursionError):
        raise HTTPException(422,'Проверьте выбранные позиции.')
    data['items']=list(dict.fromkeys(items))
    client_id=form_field(frm,'id',128,True)
    if not re.fullmatch(r'[A-Za-z0-9_.:-]{8,128}',client_id):
        raise HTTPException(422,'Некорректный номер отправки.')
    return client_id, data

def store_upload(file, storage, scanner):
    if not isinstance(file,UploadFile) or not file.filename or not file.size:
        raise HTTPException(422,'Выберите непустой файл.')
    if file.size>MAX_FILE:
        raise HTTPException(413,'Файл больше 50 МБ.')
    suffix=Path(file.filename).suffix.lower()
    signatures={'.jpg':b'\xff\xd8\xff','.jpeg':b'\xff\xd8\xff','.png':b'\x89PNG\r\n\x1a\n',
                '.dwg':b'AC10','.pdf':b'%PDF-', '.doc':b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1',
                '.xls':b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1','.zip':b'PK\x03\x04',
                '.docx':b'PK\x03\x04','.xlsx':b'PK\x03\x04'}
    if suffix not in signatures or not file.file.read(8).startswith(signatures[suffix]):
        raise HTTPException(422,'Неподдерживаемый формат или содержимое файла.')
    dest=storage/(secrets.token_hex(24)+suffix)
    try:
        file.file.seek(0)
        with dest.open('xb') as output:
            dest.chmod(0o600)
            while chunk:=file.file.read(128*1024):
                output.write(chunk)
        if scanner:
            try:
                result=subprocess.run([scanner,'--no-summary','--alert-encrypted=yes','--alert-exceeds-max=yes',str(dest)],
                                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90,check=False)
            except (OSError,subprocess.TimeoutExpired):
                raise HTTPException(503,'Проверка вложений временно недоступна. Повторите позже.')
            if result.returncode:
                raise HTTPException(422 if result.returncode==1 else 503,'Проверка вложения не пройдена.')
        return dest
    except BaseException:
        dest.unlink(missing_ok=True)
        raise

def check_content(obj, original):
    def verify(value):
        if isinstance(value,str):
            if re.search(r'[<>\x00-\x08]|^\s*(javascript|data|vbscript):',value,re.I):
                raise ValueError
        elif isinstance(value,list):
            for item in value:verify(item)
        elif isinstance(value,dict):
            for k,v in value.items():
                if k in ('__proto__','constructor','prototype'):raise ValueError
                verify(v)
        else: raise ValueError
    verify(obj)
    if not isinstance(obj,dict) or set(obj)!=set(original):raise ValueError
    for k,v in original.items():
        if type(v)!=type(obj[k]):raise ValueError
    def link(value,domains=()):
        parsed=urlsplit(value)
        if value and (parsed.scheme!='https' or not parsed.hostname or parsed.username or
                      (domains and parsed.hostname not in domains) or re.search(r'[\s"\x27\\]',value)):
            raise ValueError
    def image(value):
        if not re.fullmatch(r'(?:\./)?(?:[A-Za-z0-9_-]+/)*[\w.-]+\.(?:webp|png|jpg|jpeg|avif|svg)',value):link(value)
    if obj.get("metrikaId") and not re.fullmatch(r"[1-9]\d{1,10}",obj["metrikaId"]):raise ValueError
    for key in ('fact20','fact16','fact400','fact2'):
        if not re.fullmatch(r'[0-9]{1,6}',obj[key]):raise ValueError
    for key in ('intro','tourTitle','tourText','tourDate','tourPlan','tourTerms','caseTitle','caseCity','caseText','officeText'):
        if not obj[key].strip():raise ValueError
    seen=set()
    for x in obj['projects']:
        if not re.fullmatch('[a-z0-9-]{1,60}',x['id']) or x['id'] in seen:raise ValueError
        seen.add(x['id'])
        if not all(isinstance(x[k],str) and x[k].strip() for k in ('title','image','city','task','result')):raise ValueError
        image(x['image'])
        if any(not isinstance(v,str) for v in x.values()):raise ValueError
    for key,entry in obj['specs'].items():
        if not re.fullmatch(r'[a-z]+-\d{1,4}',key):raise ValueError
        if any(not isinstance(v,str) for v in entry.values()):raise ValueError
        if entry.get('image'):image(entry['image'])
    if obj.get("caseImage"):image(obj["caseImage"])
    if obj.get("analyticsId") and not re.fullmatch("G-[A-Za-z0-9]+",obj["analyticsId"]):raise ValueError
    if not all(isinstance(s,str) for s in obj['contacts'].values()):raise ValueError
    if set(obj['contacts'])!=set(original['contacts']):raise ValueError
    if obj['contacts']['phone'] and not re.fullmatch(r'\+?[0-9]{5,15}',re.sub(r'[. ()-]','',obj['contacts']['phone'])):raise ValueError
    if obj['contacts']['email'] and not re.fullmatch(r"[a-zA-Z0-9_+.-]+@[a-zA-Z0-9.-]+",obj['contacts']['email']):raise ValueError
    for key,hosts in {'instagram':('instagram.com','www.instagram.com'),'telegram':('t.me','telegram.me'),
                      'bot':('t.me','telegram.me'),'whatsapp':('wa.me','api.whatsapp.com')}.items():
        link(obj['contacts'].get(key,''),hosts)
    for entry in obj['posts']:
        if not all(isinstance(entry.get(k),str) and entry[k].strip() for k in ('url','image','title')):raise ValueError
        image(entry['image'])
        link(entry['url'])
        if not isinstance(entry['title'],str):raise ValueError
    for entry in obj['reviews']:
        if not all(isinstance(entry[k],str) and entry[k].strip() for k in ('quote','author')):raise ValueError
    ids=set()
    for cat in obj['categories']:
        if not re.fullmatch('[a-zA-Z0-9_-]+',cat['id']) or cat['id'] in ids:raise ValueError
        ids.add(cat['id'])
        if not isinstance(cat['title'],str) or not isinstance(cat['items'],list) or not all(isinstance(x,str) for x in cat['items']):raise ValueError
        if not all(isinstance(cat[k],str) and cat[k].strip() for k in ('description','tips')):raise ValueError
        if not cat['image'] or len(cat['title'])>160 or not cat['title'].strip() or not cat['items'] or not all(x.strip() and len(x)<=160 for x in cat['items']):raise ValueError
        if len(set(cat['items']))!=len(cat['items']):raise ValueError
        image(cat['image'])
    allowed={c['id']+'-'+str(i) for c in obj['categories'] for i in range(len(c['items']))}
    if set(obj['specs'])-allowed:raise ValueError
    if ids != {c['id'] for c in original['categories']}:raise ValueError

def create_app(site=SITE):
    origin=os.environ.get('MATERIA_ORIGIN','http://127.0.0.1:8000').rstrip('/')
    url=urlsplit(origin)
    secure=url.scheme=='https'
    if (not secure and (url.scheme!='http' or url.hostname not in ('localhost','127.0.0.1','::1'))) or not url.hostname or url.username or url.path or url.query or url.fragment:
        raise RuntimeError('Укажите MATERIA_ORIGIN в формате https://домен')
    password=os.environ.get('MATERIA_ADMIN_PASSWORD','')
    if len(password)<16:raise RuntimeError('Задайте MATERIA_ADMIN_PASSWORD длиной от 16 символов')
    manager=os.environ.get('MATERIA_MANAGER_PASSWORD','')
    if manager and (len(manager)<16 or manager==password):raise RuntimeError('Задайте отдельный пароль менеджера от 16 символов')
    otp={}
    for role in ('admin','manager'):
        secret=os.environ.get('MATERIA_'+role.upper()+'_TOTP','')
        if secret:otp[role]=TOTP(base64.b32decode(secret.strip().upper()),6,SHA1(),30)
    if secure and ('admin' not in otp or (manager and 'manager' not in otp)):
        raise RuntimeError('При HTTPS настройте двухфакторный вход для каждой активной роли.')
    otp_field='<label>Код из приложения <input name="otp" inputmode="numeric" autocomplete="one-time-code" maxlength="6"></label>' if otp else ''
    home=Path(os.environ.get('MATERIA_DATA',str(Path.home()/'.local/share/materia'))).resolve()
    if home.is_relative_to(site.resolve()):raise RuntimeError('Хранилище должно быть вне site/')
    home.mkdir(mode=0o700,parents=True,exist_ok=True)
    storage=home/'uploads'
    storage.mkdir(mode=0o700,exist_ok=True)
    if storage.resolve().is_relative_to(site.resolve()):raise RuntimeError('Хранилище должно быть вне site/')
    dbpath=home/'materia.sqlite3'
    scanner=os.environ.get('MATERIA_SCANNER','clamscan')
    if not scanner and secure:raise RuntimeError('Для HTTPS укажите путь к ClamAV')
    token=os.environ.get('MATERIA_TELEGRAM_TOKEN')
    chat=os.environ.get('MATERIA_TELEGRAM_CHAT_ID')
    cookie='__Host-materia' if secure else 'materia_local'
    @contextlib.contextmanager
    def db():
        with contextlib.closing(sqlite3.connect(dbpath,timeout=5)) as con:
            con.row_factory=sqlite3.Row
            with con:yield con
    with db() as con:
        con.executescript(SCHEMA)
    dbpath.chmod(0o600)
    langs={'ru':1,'kk':2,'en':3}
    def defaults(lang='ru'):
        path=site/('' if lang=='ru' else lang)/'content.json'
        return json.loads(path.read_text())
    def content(lang='ru'):
        values=defaults(lang)
        with db() as con:row=con.execute('SELECT value FROM content WHERE id=?',(langs[lang],)).fetchone()
        if row:
            stored=json.loads(row[0])
            stored['contacts']={**values['contacts'],**stored.get('contacts',{})}
            values.update(stored)
        if lang!='ru':
            shared=content()
            for key in ('analyticsId','metrikaId','fact20','fact16','fact400','fact2'):
                values[key]=shared[key]
            for key in ('email','phone','telegram','instagram','whatsapp','bot'):
                values['contacts'][key]=shared['contacts'][key]
        return values
    def limit(request,bucket,total,seconds):
        now=int(time.time())
        key=digest(bucket+request.client.host)
        with db() as con:
            con.execute('DELETE FROM limits WHERE expiry<=?',(now,))
            con.execute('INSERT INTO limits VALUES(?,1,?) ON CONFLICT(key) DO UPDATE SET attempts=attempts+1',(key,now+seconds))
            count=con.execute('SELECT attempts FROM limits WHERE key=?',(key,)).fetchone()[0]
        if count>total:raise HTTPException(429,'Слишком много попыток. Повторите позже.')
    wake=asyncio.Event()
    async def notifications():
        async with httpx.AsyncClient(timeout=12,trust_env=False) as client:
            while True:
                wake.clear()
                now=int(time.time())
                with db() as con:
                    row=con.execute('UPDATE leads SET retry_after=? WHERE number=(SELECT number FROM leads WHERE notified=0 AND retry_after<=? ORDER BY number LIMIT 1) RETURNING number',(now+300,now)).fetchone()
                if row:
                    num=row[0]
                    try:
                        result=await client.post('https://api.telegram.org/bot'+token+'/sendMessage',
                            json={'chat_id':chat,'text':f'MATERIA №{num}\n{origin}/admin/leads/{num}','disable_web_page_preview':True})
                        if result.is_success and result.json().get('ok'):
                            with db() as con:con.execute('UPDATE leads SET notified=1 WHERE number=?',(num,))
                    except (httpx.HTTPError,ValueError):pass
                else:
                    with contextlib.suppress(TimeoutError):await asyncio.wait_for(wake.wait(),30)
    @contextlib.asynccontextmanager
    async def lifespan(app):
        task=asyncio.create_task(notifications()) if token and chat else None
        try:yield
        finally:
            if task:
                task.cancel()
                with contextlib.suppress(asyncio.CancelledError):await task

    async def media(request):
        name=request.path_params['name']
        with db() as con:
            row=con.execute('SELECT bytes FROM public_media WHERE name=?',(name,)).fetchone()
        if not row:raise HTTPException(404,'Нет изображения.')
        return Response(row[0],media_type='image/png' if name.endswith('.png') else 'image/jpeg',
                        headers={'Cache-Control':'public, max-age=86400','Content-Security-Policy':"default-src 'none'; sandbox"})
    async def upload_photo(request,session):
        if not secrets.compare_digest(digest(request.headers.get('x-csrf','')),digest(session['csrf'])):return error('Обновите страницу.',403)
        limit(request,'photo',50,600)
        async with request.form(max_files=1,max_fields=1) as form:
            f=form.get('photo')
            if not isinstance(f,UploadFile) or Path(f.filename or '').suffix.lower() not in ('.jpg','.jpeg','.png'):
                return error('Выберите JPG или PNG.',422)
            tmp=await run_in_threadpool(store_upload,f,storage,scanner)
            try:
                def verify_image():
                    from PIL import Image
                    with Image.open(tmp,formats=['JPEG','PNG']) as image:
                        if image.width*image.height>32_000_000:raise ValueError
                        if image.format!=('PNG' if tmp.suffix=='.png' else 'JPEG'):raise ValueError
                        image.verify()
                    return tmp.read_bytes()
                blob=await run_in_threadpool(verify_image)
            except (ValueError,OSError,SyntaxError,ImageError):
                return error('Изображение повреждено или слишком велико.',422)
            finally:tmp.unlink(missing_ok=True)
        with db() as con:con.execute('INSERT INTO public_media VALUES (?,?)',(tmp.name,blob))
        return JSONResponse({'url':'media/'+tmp.name},201)
    async def runtime(request):
        lang=request.query_params.get('lang','ru')
        if lang not in langs:raise HTTPException(404,'Язык не поддерживается.')
        if request.url.path.endswith('.js'):
            code='window.MATERIA_SERVER=true;window.MATERIA_LIVE='+json.dumps(content(lang),ensure_ascii=True)+';'
            return Response(code,media_type='application/javascript')
        return JSONResponse(content(lang))
    async def leads(request):
        limit(request,'leads',12,600)
        if request.headers.get('content-type','').split(';')[0].strip()!='multipart/form-data':
            return error('Ожидается форма проекта.',415)
        async with request.form(max_files=1,max_fields=25,max_part_size=32768) as form:
            client_id,details=parse_lead(form)
            def reply(n,duplicate):return JSONResponse({'ok':True,'id':n,'number':n,'duplicate':duplicate},200 if duplicate else 201)
            with db() as con:
                row=con.execute('SELECT number FROM leads WHERE client_id=?',(client_id,)).fetchone()
                if row:return reply(row[0],True)
            upload=None
            if 'file' in form:upload=await run_in_threadpool(store_upload,form['file'],storage,scanner)
            try:
                with db() as con:
                    created=datetime.datetime.now(datetime.UTC).isoformat(timespec='seconds')
                    row=con.execute('INSERT INTO leads(client_id,created,status,details,attachment) VALUES(?,?,?,?,?) ON CONFLICT(client_id) DO NOTHING RETURNING number',
                        (client_id,created,STATES[0],json.dumps(details,ensure_ascii=False),upload.name if upload else None)).fetchone()
                    if not row:
                        if upload:upload.unlink(missing_ok=True)
                        return reply(con.execute('SELECT number FROM leads WHERE client_id=?',(client_id,)).fetchone()[0],True)
            except BaseException:
                if upload:upload.unlink(missing_ok=True)
                raise
            wake.set()
            return reply(row[0],False)

    def render(title,body,csrf=None,status=200):
        nav=''
        if csrf:
            nav=f'<nav><a href="/admin">Заявки</a><a href="/admin/content">Сайт</a><form action="/admin/logout" method="post">{csrf}<button>Выйти</button></form></nav>'
        return HTMLResponse(f"""<!doctype html><html lang="ru"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} · MATERIA</title>
<style>
@font-face{{font-family:Onest;src:url('/assets/onest.woff2')}}@font-face{{font-family:Prata;src:url('/assets/prata.woff2')}}
*{{box-sizing:border-box}}body{{max-width:1100px;margin:auto;background:#F7F5F1;color:#1D2925;padding:2vw 5vw 10vw;font:16px/1.5 Onest,sans-serif}}
h1,h2,h3,summary{{font:400 clamp(30px,4vw,54px)/1.14 Prata,serif;color:#233A32;letter-spacing:-.035em}}
h2,summary{{font-size:26px}}h3{{font-size:21px}}summary{{cursor:pointer;padding:23px 0}}details{{border-top:1px solid #233A324D}}
nav,header,.row,.toolbar{{display:flex;align-items:center;gap:16px;flex-wrap:wrap}}
header,.row{{justify-content:space-between;border-bottom:1px solid #233A324D;padding:16px 0}}
strong{{letter-spacing:.18em}}a{{color:inherit}}button,input,select,textarea{{font:inherit;border-radius:0;padding:10px;border:1px solid #233A3280}}
input:not([type=hidden]),textarea{{width:100%;display:block;background:#F7F5F1;color:#1D2925;margin-top:6px}}
button{{background:#233A32;color:#F7F5F1;padding-inline:18px;cursor:pointer}}button:hover,button:focus{{background:#8F5F33}}
button:disabled{{opacity:.6}}.langs{{margin:24px 0;gap:24px}}.langs [aria-current]{{font-weight:700;color:#8F5F33}}
textarea{{height:108px;resize:vertical}}textarea#raw{{height:56vh;font:14px/1.5 monospace}}
p,dd,.row{{overflow-wrap:anywhere}}dt,small{{color:#233A32}}dd{{margin:0 0 16px;white-space:pre-wrap}}label{{display:block;margin:18px 0}}
.editor-group{{padding:12px 20px;background:#E7E2D6;margin:0 0 20px}}.editor-group details{{margin:10px 0}}
.editor-actions{{padding:16px 0;position:sticky;bottom:0;background:#F7F5F1;border-top:1px solid #233A324D}}
.status{{font-weight:600;color:#8F5F33}}img{{width:180px;height:auto;display:block;margin:7px 0}}
</style>
<header><strong>MATERIA</strong>{nav}</header><main><h1>{title}</h1>{body}</main></html>""",status_code=status)

    def new_session(request,role,response):
        sid=secrets.token_urlsafe(32)
        csrf=secrets.token_urlsafe(32)
        ttl=3600 if role else 600
        with db() as con:
            con.execute('DELETE FROM sessions WHERE sid=? OR expires<?',(digest(request.cookies.get(cookie,'')),time.time()))
            con.execute('INSERT INTO sessions VALUES(?,?,?,?)',(digest(sid),csrf,role,int(time.time())+ttl))
        out=response(csrf)
        out.set_cookie(cookie,sid,max_age=ttl,secure=secure,httponly=True,samesite='strict',path='/')
        return out

    async def admin(request):
        sid=digest(request.cookies.get(cookie,''))
        with db() as con:
            session=con.execute('SELECT * FROM sessions WHERE sid=? AND expires>?',(sid,time.time())).fetchone()
        post=request.method=='POST'
        path=request.url.path
        if path=='/admin/login' and not post:
            if session and session['role']:return RedirectResponse('/admin',303)
            limit(request,'session',40,600)
            return new_session(request,'',lambda code:render('Вход в кабинет',f'''
<form method="post"><input type="hidden" name="csrf" value="{code}">
<label>Пароль <input required type="password" name="password" autocomplete="current-password"></label>{otp_field}<button>Войти</button></form>'''))
        if not session or (not session['role'] and path!='/admin/login'):
            return RedirectResponse('/admin/login',303)
        if path in ('/admin/content','/admin/editor.js','/admin/photo') and session['role']!='admin':
            return error('Содержание доступно администратору.',403)
        if path=='/admin/editor.js':
            return FileResponse(Path(__file__).with_name('editor.js'),media_type='application/javascript')
        if path=='/admin/photo':return await upload_photo(request,session)
        if post:
            if request.headers.get('content-type','').split(';')[0]!='application/x-www-form-urlencoded':return error('Ожидается форма.',415)
            form=await request.form()
            if not secrets.compare_digest(digest(form.get('csrf','')),digest(session['csrf'])):return error('Обновите страницу.',403)
            if path=='/admin/login':
                limit(request,'login',6,600)
                candidate=digest(form.get('password',''))
                role='admin' if secrets.compare_digest(candidate,digest(password)) else ('manager' if manager and secrets.compare_digest(candidate,digest(manager)) else '')
                if role in otp:
                    slot=int(time.time())//30
                    code=form.get('otp','').encode()
                    valid=any(secrets.compare_digest(otp[role].generate(t*30),code) for t in (slot-1,slot,slot+1))
                    with db() as con:
                        if not valid or not con.execute('INSERT OR IGNORE INTO limits VALUES(?,1,?)',(digest(role+form.get('otp','')),int(time.time())+120)).rowcount:role=''
                if not role:
                    return render('Вход не выполнен','<a href="/admin/login">Попробовать ещё раз</a>',status=403)
                return new_session(request,role,lambda _:RedirectResponse('/admin',303))
        if session['role']=='manager' and path=='/admin/content':return error('Содержание доступно администратору.',403)
        csrf=f'<input type="hidden" name="csrf" value="{session["csrf"]}">'
        if path=='/admin/logout':
            with db() as con:con.execute('DELETE FROM sessions WHERE sid=?',(sid,))
            response=RedirectResponse('/admin/login',303)
            response.delete_cookie(cookie,path='/',secure=secure,httponly=True,samesite='strict')
            return response
        if path=='/admin/content':
            lang=request.query_params.get('lang','ru')
            if lang not in langs:return error('Язык не поддерживается.',404)
            msg='Изменения опубликованы.'  if request.query_params.get('saved') else ''
            raw=json.dumps(content(lang),ensure_ascii=False,indent=2)
            revision=digest(raw)
            if post:
                raw=form.get('content','')
                try:
                    obj=json.loads(raw)
                    check_content(obj,defaults(lang))
                    raw.encode('utf-8')
                except (ValueError,KeyError,TypeError,RecursionError,AttributeError):
                    msg='Не удалось сохранить. Проверьте JSON, поля каталога и ссылки HTTPS.'
                else:
                    with db() as con:
                        con.execute('BEGIN IMMEDIATE')
                        if form.get('revision') and form['revision']!=digest(json.dumps(content(lang),ensure_ascii=False,indent=2)):
                            return error('Другой сотрудник изменил страницу. Обновите её перед сохранением.',409)
                        con.execute('INSERT OR REPLACE INTO content VALUES (?,?)',(langs[lang],raw))
                    return RedirectResponse('/admin/content?saved=1'+('' if lang=='ru' else '&lang='+lang),303)
            tabs=''.join('<a href="/admin/content?lang='+l+'"'+(' aria-current="page"' if lang==l else '')+'>'+name+'</a>' for l,name in [('ru','Русский'),('kk','Қазақша'),('en','English')])
            return render('Содержание сайта',f'''<p role="status" class="status">{msg}</p>
<nav class="langs">{tabs}</nav>
<p>Тексты и карточки меняются для выбранного языка. Цифры, телефон, почта, ссылки и счётчики общие. Настройте их в русской версии.</p>
<form id="editor" data-locale="{lang}" method="post">{csrf}<input name="revision" type="hidden" value="{revision}">
<div id="groups"></div><details id="source" open><summary>Исходные данные</summary>
<textarea id="raw" name="content" spellcheck="false">{escape(raw)}</textarea></details>
<div class="editor-actions toolbar"><button id="save" type="submit">Сохранить и опубликовать</button><span id="notice" role="status"></span></div></form>
<script src="/admin/editor.js" defer></script>''',csrf,422 if post else 200)
        number=request.path_params.get('number')
        if number is not None:
            with db() as con:
                lead=con.execute('SELECT * FROM leads WHERE number=?',(number,)).fetchone()
                if not lead:raise HTTPException(404,'Заявка не найдена.')
                if path.endswith('/file'):
                    name=lead['attachment']
                    if not name or not (storage/name).is_file():raise HTTPException(404,'Нет вложения.')
                    return FileResponse(storage/name,filename=f'project-{number}'+Path(name).suffix,media_type='application/octet-stream')
                if post:
                    if form.get('status') not in STATES:return error('Выберите статус.')
                    con.execute('UPDATE leads SET status=? WHERE number=?',(form['status'],number))
                    return RedirectResponse(path,303)
            details=json.loads(lead['details'])
            details['items']=', '.join(details['items'])
            fields=''.join(f'<dt>{title}</dt><dd>{escape(details[k])}</dd>' for k,title in FIELDS.items() if details.get(k))
            options=''.join('<option'+(' selected' if s==lead['status'] else '')+'>'+s+'</option>' for s in STATES)
            download=f'<a href="{path}/file">Скачать вложение</a>' if lead['attachment'] else ''
            return render(f'Заявка №{number}',f'''<p>{lead['created']}</p>
<form method="post">{csrf}<label>Статус <select name="status">{options}</select></label>
<button>Сохранить</button></form><dl>{fields}</dl>{download}''',csrf)
        page=request.query_params.get('page','1')
        page=int(page) if re.fullmatch('[1-9][0-9]{0,6}',page) else 1
        with db() as con:
            rows=con.execute('SELECT * FROM leads ORDER BY number DESC LIMIT 51 OFFSET ?',((page-1)*50,)).fetchall()
        body=''
        for row in rows[:50]:
            d=json.loads(row['details'])
            body+=f'''<a class="row" href="/admin/leads/{row['number']}"><b>№{row['number']} · {escape(d['name'])}</b>
<span>{escape(d['city'])}</span><span>{row['status']}</span><small>{row['created']}</small></a>'''
        if page>1:body+=f'<a href="?page={page-1}">← Новее</a> '
        if len(rows)>50:body+=f'<a href="?page={page+1}">Ранее →</a>'
        return render('Заявки',body or '<p>Заявок пока нет.</p>',csrf)

    async def http_error(request,exc):return error(str(exc.detail),exc.status_code)
    app=Starlette(routes=[
        Route('/media/{name:str}',media),Route('/admin/editor.js',admin),Route('/admin/photo',admin,methods=['POST']),
        Route('/api/content',runtime),Route('/api/runtime.js',runtime),
        Route('/api/leads',leads,methods=['POST']),
        Route('/admin',admin),Route('/admin/logout',admin,methods=['POST']),
        Route('/admin/login',admin,methods=['GET','POST']),
        Route('/admin/content',admin,methods=['GET','POST']),
        Route('/admin/leads/{number:int}',admin,methods=['GET','POST']),
        Route('/admin/leads/{number:int}/file',admin),
        Mount('/',app=StaticFiles(directory=site,html=True))
    ],lifespan=lifespan,exception_handlers={HTTPException:http_error})

    from starlette.middleware.base import BaseHTTPMiddleware
    async def security(request,call_next):
        if request.url.scheme!=url.scheme or request.headers.get('host','').lower()!=url.netloc.lower():
            return error('Используйте основной адрес сайта.',403)
        if request.method=='POST':
            if request.headers.get('origin')!=origin:return error('Требуется отправка с сайта.',403)
            size=request.headers.get('content-length','')
            if not re.fullmatch('[0-9]{1,10}',size) or 'transfer-encoding' in request.headers:return error('Укажите размер формы.',411)
            if int(size)>(MAX_BODY if request.url.path=='/api/leads' else (12*1024*1024 if request.url.path=='/admin/photo' else 1024*1024)):return error('Слишком большой запрос.',413)
        response=await call_next(request)
        response.headers.update({'X-Content-Type-Options':'nosniff','Referrer-Policy':'same-origin','X-Frame-Options':'DENY'})
        if secure:response.headers['Strict-Transport-Security']='max-age=31536000'
        if request.url.path.startswith(('/admin','/api/')):
            response.headers['Cache-Control']='private, no-store'
        if request.url.path.startswith('/admin'):
            response.headers['Content-Security-Policy']="default-src 'none'; style-src 'unsafe-inline'; script-src 'self'; connect-src 'self'; img-src 'self'; font-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
        return response
    app.add_middleware(BaseHTTPMiddleware,dispatch=security)
    return app
