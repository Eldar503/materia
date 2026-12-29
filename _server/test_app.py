"""In-process tests only. File access is limited to a disposable test directory and site/content.json."""
import unittest, json, os, re, tempfile, secrets, shutil, uuid, sqlite3
from unittest.mock import patch
from pathlib import Path
from starlette.testclient import TestClient
import app

class Tests(unittest.TestCase):
    origin='http://127.0.0.1:8000'
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)
        site=self.path/'site'
        site.mkdir()
        shutil.copy(app.SITE/'content.json',site)
        (site/'index.html').write_text('MATERIA')
        self.password=secrets.token_urlsafe(32)
        env=dict(MATERIA_ADMIN_TOTP='',MATERIA_MANAGER_TOTP='',MATERIA_MANAGER_PASSWORD='',MATERIA_ORIGIN=self.origin,MATERIA_DATA=str(self.path/'private'),MATERIA_SCANNER='',
            MATERIA_ADMIN_PASSWORD=self.password,MATERIA_TELEGRAM_CHAT_ID='',MATERIA_TELEGRAM_TOKEN='')
        with patch.dict(os.environ,env):
            self.client=TestClient(app.create_app(site),base_url=self.origin,headers={'origin':self.origin},follow_redirects=False)
        self.addCleanup(self.client.close)
        self.data={'name':'Пример <script>','city':'Тест','contact':'@example','consent':'yes','id':str(uuid.uuid4()),
                   'source':self.origin+'/test?utm_source=example','items':'["Столы"]'}
    def csrf(self,path):
        return re.search('name="csrf" value="([^"]+)"',self.client.get(path).text)[1]
    def login(self):
        csrf=self.csrf('/admin/login')
        self.assertEqual(self.client.post('/admin/login',data={'password':self.password,'csrf':csrf}).status_code,303)
        return self.csrf('/admin')
    def send(self,attachment=None,headers=None,**changes):
        fields={k:(None,v) for k,v in {**self.data,**changes}.items()}
        if attachment:fields['file']=attachment
        return self.client.post('/api/leads',files=fields,headers=headers)
    def test_form(self):
        self.assertEqual(self.send(consent='').status_code,422)
        self.assertEqual(self.send(contact='x').status_code,422)
        self.assertEqual(self.send(items='{}').status_code,422)
        self.assertEqual(self.send(website='spam').status_code,422)
        self.assertEqual(self.send(headers={'Origin':'https://example.com'}).status_code,403)
        self.assertEqual(self.send().status_code,201)
        self.assertEqual(self.send().json(),dict(number=1,id=1,ok=True,duplicate=True))
        self.assertEqual(self.client.get('/admin/leads/1').status_code,303)
        csrf=self.login()
        body=self.client.get('/admin/leads/1').text
        self.assertIn('&lt;script&gt;',body)
        self.assertIn('utm_source',body)
        self.assertEqual(self.client.post('/admin/leads/1',data={'csrf':csrf,'status':app.STATES[1]}).status_code,303)
        self.assertIn('В работе',self.client.get('/admin').text)
    def test_file(self):
        self.assertEqual(self.send(('x.pdf',b'not-pdf')).status_code,422)
        with patch.object(app,'MAX_FILE',5):self.assertEqual(self.send(('x.pdf',b'%PDF-1.7')).status_code,413)
        self.assertEqual(self.send(('../../fake.pdf',b'%PDF-1.7')).status_code,201)
        self.assertEqual(self.client.get('/admin/leads/1/file').status_code,303)
        self.assertEqual(self.client.get('/uploads/fake.pdf').status_code,404)
        self.login()
        self.assertEqual(self.client.get('/admin/leads/1/file').content,b'%PDF-1.7')
    def test_admin(self):
        self.assertEqual(self.client.get('/').text,'MATERIA')
        self.assertEqual(self.client.get('/admin').status_code,303)
        csrf=self.csrf('/admin/login')
        self.assertEqual(self.client.post('/admin/login',data={'csrf':csrf,'password':'wrong'}).status_code,403)
        self.assertEqual(self.client.post('/admin/login',data={'csrf':'wrong','password':self.password}).status_code,403)
        csrf=self.login()
        self.assertEqual(self.client.post('/admin/content',data={'csrf':'no'}).status_code,403)
        obj=self.client.get('/api/content').json()
        obj['tourDate']='Пример'
        form=lambda:{'content':json.dumps(obj),'csrf':csrf}
        self.assertEqual(self.client.post('/admin/content',data=form()).status_code,303)
        self.assertEqual(self.client.get('/api/content').json(),obj)
        self.assertIn('window.MATERIA_SERVER=true;',self.client.get('/api/runtime.js').text)
        obj['contacts']['telegram']='javascript:void(0)'
        self.assertEqual(self.client.post('/admin/content',data=form()).status_code,422)
        self.client.post('/admin/logout',data={'csrf':csrf})
        self.assertEqual(self.client.get('/admin').status_code,303)
    def test_https_otp(self):
        origin='https://materia.example'
        secret=secrets.token_bytes(20)
        with patch.dict(os.environ,{'MATERIA_ADMIN_PASSWORD':self.password,'MATERIA_ORIGIN':origin,
                     'MATERIA_DATA':str(self.path/'secure'),'MATERIA_SCANNER':'clamscan',
                     'MATERIA_ADMIN_TOTP':app.base64.b32encode(secret).decode(),'MATERIA_MANAGER_PASSWORD':'',
                     'MATERIA_MANAGER_TOTP':'','MATERIA_TELEGRAM_TOKEN':'','MATERIA_TELEGRAM_CHAT_ID':''}):
            secure=app.create_app(self.path/'site')
        with TestClient(secure,base_url=origin,headers={'origin':origin},follow_redirects=False) as browser:
            page=browser.get('/admin/login')
            self.assertIn('Secure',page.headers['set-cookie'])
            self.assertIn('HttpOnly',page.headers['set-cookie'])
            data={'password':self.password,'csrf':re.search('name="csrf" value="([^"]+)"',page.text)[1]}
            self.assertEqual(browser.post('/admin/login',data=data).status_code,403)
            data['otp']=app.TOTP(secret,6,app.SHA1(),30).generate(int(app.time.time())).decode()
            self.assertEqual(browser.post('/admin/login',data=data).status_code,303)
            self.assertEqual(browser.get('/admin').status_code,200)
    def test_origin_limit(self):
        self.assertEqual(self.client.get('/admin',headers={'host':'example.com'}).status_code,403)
        for _ in range(12):self.send()
        self.assertEqual(self.send().status_code,429)
        with patch.dict(os.environ,{'MATERIA_ORIGIN':'http://example.com'}):
            with self.assertRaises(RuntimeError):app.create_app()
if __name__=='__main__':unittest.main()
