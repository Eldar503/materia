"""MATERIA Telegram intake worker. Run one instance next to app.py.

Only the website process delivers lead notifications. All Telegram conversations
and manager replies use the same private SQLite database and attachment store.
"""
from __future__ import annotations

import argparse
import asyncio
import contextlib
import datetime as dt
import json
import os
import re
import secrets
import sqlite3
import shutil
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

import httpx
from starlette.datastructures import UploadFile
from starlette.exceptions import HTTPException

if __package__:
    from . import app
else:
    import app

# Telegram's hosted getFile endpoint has a lower limit than the site's form.
FILE_LIMIT = min(20 * 1024 * 1024, app.MAX_FILE)
FORMATS = {'.pdf', '.doc', '.docx', '.xls', '.xlsx', '.dwg', '.png', '.jpg', '.jpeg', '.zip'}
DAY = 86400
BACK, HELP = 'Назад', 'Позвать менеджера'
AGREE, REQUEST = 'Согласен', 'Согласен и зову менеджера'
CONFIRM, RESET = 'Подтвердить заявку', 'Новая заявка'
SEND_PHONE, USE_CHAT = 'Отправить мой номер', 'Ответить в Telegram'
PROJECTS = ['Дом или квартира', 'Дизайн-проект', 'Бизнес / HoReCa']
NEEDS = ['Мебель', 'Освещение', 'Отделка', 'Сантехника', 'Всё под ключ']
BUDGETS = ['Пока не знаю', 'До $10 000', '$10 000 – 50 000', 'Свыше $50 000']
PRIVACY = 'Подтверждая согласие, вы разрешаете MATERIA использовать имя из профиля и указанные вами данные для обработки обращения.'
BOT_SCHEMA = """
CREATE TABLE IF NOT EXISTS tg_progress (
 bot TEXT PRIMARY KEY, next_id INTEGER NOT NULL, expires INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS tg_drafts (
 key TEXT PRIMARY KEY, draft TEXT NOT NULL, expires INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS tg_links (
 lead INTEGER PRIMARY KEY REFERENCES leads(number) ON DELETE CASCADE,
 bot TEXT NOT NULL, chat INTEGER NOT NULL, expires INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS tg_outbox (
 seq INTEGER PRIMARY KEY AUTOINCREMENT, bot TEXT NOT NULL, chat INTEGER NOT NULL,
 payload TEXT NOT NULL, retry INTEGER NOT NULL DEFAULT 0, attempts INTEGER NOT NULL DEFAULT 0,
 expires INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS tg_queue ON tg_outbox(bot,chat,seq);
"""


@dataclass(frozen=True)
class Settings:
    home: Path
    origin: str
    manager: int
    scanner: str
    zone: ZoneInfo
    days: tuple[int, ...]
    opens: dt.time
    closes: dt.time

    @classmethod
    def load(cls):
        origin = os.environ.get('MATERIA_ORIGIN', '').rstrip('/')
        url = urlsplit(origin)
        if (url.scheme != 'https' or not url.hostname or url.username or url.query
                or url.fragment or url.path or any(c.isspace() for c in origin)):
            raise ValueError('Укажите MATERIA_ORIGIN с https:// и доменом сайта.')
        manager = os.environ.get('MATERIA_TELEGRAM_MANAGER_ID', '')
        if not re.fullmatch('[1-9][0-9]{0,15}', manager):
            raise ValueError('Укажите личный числовой MATERIA_TELEGRAM_MANAGER_ID.')
        home = Path(os.getenv('MATERIA_DATA', Path.home()/'.local/share/materia')).resolve()
        if (home.is_relative_to(app.SITE.resolve()) or
                (home/'uploads').resolve().is_relative_to(app.SITE.resolve()) or
                not (home/'materia.sqlite3').is_file() or not (home/'uploads').is_dir()):
            raise ValueError('Сначала запустите сайт и проверьте каталог MATERIA_DATA вне site/.')
        scanner = os.getenv('MATERIA_SCANNER', 'clamscan')
        if not scanner:
            raise ValueError('Для вложений бота укажите MATERIA_SCANNER.')
        zone = ZoneInfo(os.getenv('MATERIA_BOT_TIMEZONE', 'Asia/Bishkek'))
        days = tuple(map(int, os.getenv('MATERIA_BOT_DAYS', '1,2,3,4,5').split(',')))
        start, end = map(dt.time.fromisoformat, os.getenv('MATERIA_BOT_HOURS', '09:00-18:00').split('-'))
        if start >= end or not days or not set(days) <= set(range(1, 8)):
            raise ValueError('Проверьте MATERIA_BOT_DAYS и MATERIA_BOT_HOURS.')
        return cls(home, origin, int(manager), scanner, zone, days, start, end)

    def hours(self, now: int) -> str:
        local = dt.datetime.fromtimestamp(now, self.zone)
        if local.isoweekday() in self.days and self.opens <= local.time() < self.closes:
            return 'Менеджер ответит в рабочее время.'
        for shift in range(8):
            date = local.date() + dt.timedelta(days=shift)
            start = dt.datetime.combine(date, self.opens, self.zone)
            if date.isoweekday() in self.days and start > local:
                return f'Сейчас мы не работаем. Менеджер сможет ответить {start:%d.%m} с {start:%H:%M} ({self.zone.key}).'


class TelegramError(Exception):
    """Keep URLs and credentials out of exception messages."""
    def __init__(self, code=0, after=0):
        self.code, self.after = code, after
        super().__init__('Ошибка Telegram API')


class Telegram:
    def __init__(self, client, token):
        self.client = client
        self.root = 'https://api.telegram.org/bot' + token + '/'
        self.files = 'https://api.telegram.org/file/bot' + token + '/'

    async def call(self, method, **params):
        try:
            response = await self.client.post(self.root + method, json=params)
            data = response.json()
            if not response.is_success or not data.get('ok'):
                raise TelegramError(data.get('error_code', response.status_code),
                                    int(data.get('parameters', {}).get('retry_after', 0)))
            return data['result']
        except (httpx.HTTPError, KeyError, ValueError, TypeError, AttributeError):
            raise TelegramError() from None

    async def upload(self, file, settings):
        info = await self.call('getFile', file_id=file['id'])
        path = info.get('file_path', '')
        if (not re.fullmatch(r'[A-Za-z0-9_./-]+', path) or path.startswith('/')
                or '..' in path.split('/') or info.get('file_size', 0) > FILE_LIMIT):
            raise TelegramError(400)
        size = 0
        with tempfile.SpooledTemporaryFile(max_size=1024*1024, dir=settings.home) as stream:
            try:
                async with self.client.stream('GET', self.files + path) as response:
                    if not response.is_success:
                        raise TelegramError(response.status_code)
                    async for chunk in response.aiter_bytes(chunk_size=65536):
                        size += len(chunk)
                        if size > FILE_LIMIT:
                            raise TelegramError(413)
                        stream.write(chunk)
            except httpx.HTTPError:
                raise TelegramError() from None
            if not size or (info.get('file_size') and info['file_size'] != size):
                raise TelegramError(400)
            stream.seek(0)
            upload = UploadFile(stream, size=size, filename='project' + file['suffix'])
            return await asyncio.to_thread(app.store_upload, upload, settings.home/'uploads', settings.scanner)


def buttons(text, rows=None, *, navigation=True):
    rows = list(rows or [])
    if navigation:
        rows.append([BACK, HELP])
    payload = {'text': text, 'link_preview_options': {'is_disabled': True}}
    if rows:
        payload['reply_markup'] = {'resize_keyboard': True, 'keyboard': [
            [{'text': s, **({'request_contact': True} if s == SEND_PHONE else {})} for s in row]
            for row in rows]}
    return payload


def attachment(message):
    if message.get('photo'):
        info, ext = message['photo'][-1], '.jpg'
    else:
        info = message.get('document', {})
        ext = Path(info.get('file_name', '')).suffix.lower()
    if ext not in FORMATS or not info.get('file_id') or info.get('file_size', 0) > FILE_LIMIT:
        return None
    return {'id': info['file_id'], 'suffix': ext}


class Worker:
    """Poll and write once, then deliver from an independent durable outbox."""
    def __init__(self, settings, api, bot_id):
        self.settings, self.api = settings, api
        self.bot = str(bot_id)
        self.wake = asyncio.Event()
        self.db = sqlite3.connect(settings.home/'materia.sqlite3', timeout=10)
        self.db.row_factory = sqlite3.Row
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.executescript(app.SCHEMA + BOT_SCHEMA)

    def offset(self, now):
        progress = self.db.execute('SELECT next_id FROM tg_progress WHERE bot=? AND expires>?',
                                   (self.bot, now)).fetchone()
        return progress[0] if progress else 0

    def expire(self, now):
        with self.db:
            for table in ('tg_links','tg_outbox','tg_progress','tg_drafts'):
                self.db.execute(f'DELETE FROM {table} WHERE expires<=?', (now,))
            self.db.execute('DELETE FROM limits WHERE expiry<=?', (now,))

    def queue(self, chat, payload, now):
        self.db.execute('INSERT INTO tg_outbox(bot,chat,payload,expires) VALUES(?,?,?,?)',
                        (self.bot, chat, json.dumps(payload, ensure_ascii=False), now+DAY))
        self.wake.set()

    def draft(self, key, now):
        row = self.db.execute('SELECT draft FROM tg_drafts WHERE key=? AND expires>?', (key,now)).fetchone()
        return json.loads(row[0]) if row else {}

    def limited(self, key, category, count, now):
        digest = app.digest('tg-'+category+key)
        with self.db:
            self.db.execute('DELETE FROM limits WHERE key=? AND expiry<=?', (digest, now))
            current = self.db.execute('INSERT INTO limits VALUES(?,1,?) ON CONFLICT(key) DO UPDATE SET attempts=attempts+1 RETURNING attempts',
                                      (digest, now+600)).fetchone()
        return current[0] > count

    def prompt(self, d, now, note=''):
        stage = d.get('step', 0)
        rows = []
        if not stage:
            text = ('Здравствуйте! Это MATERIA. Подберём мебель, свет и отделку с фабрик Китая.\n\n'
                    + PRIVACY + '\nПолитика обработки данных\n' + self.settings.origin + '/privacy.html')
            if self.settings.hours(now).startswith('Сейчас'):
                text+='\n\n'+self.settings.hours(now)
            rows = [[AGREE], ['Отменить']]
        elif stage == 1:
            text, rows = 'Какой у вас проект?', [[p] for p in PROJECTS]
        elif stage == 2:
            text = 'Что подобрать? Отметьте нужные направления и нажмите «Далее».'
            rows = [[('✓ ' if item in d['items'] else '') + item] for item in NEEDS] + [['Далее']]
        elif stage == 3:
            text = 'В каком городе находится объект?'
            if d.get('city'): rows = [[d['city']]]
        elif stage == 4:
            text, rows = 'Какой бюджет планируете?', [[item] for item in BUDGETS]
        elif stage == 5:
            text = ('Как с вами связаться? Можно оставить свой номер, написать @имя '
                    'или получить ответ в этом чате.')
            rows = [[SEND_PHONE], [USE_CHAT]]
        elif stage == 6:
            text = ('Прикрепите одно фото или файл проекта до 20 МБ. Подойдут PDF, Word, Excel, DWG, JPG, PNG или ZIP. '
                    'Вложения от 20 до 50 МБ можно отправить через форму на сайте.\n' + self.settings.origin + '/#ask')
            if 'file' in d: rows.append(['Оставить вложение'])
            rows.append(['Пропустить'])
        elif stage == 7:
            contact = d['contact']
            if contact != USE_CHAT and not contact.startswith('@'):
                contact = 'Телефон ••• ' + re.sub(r'\D','',contact)[-4:]
            file = d['file']['suffix'][1:].upper() if 'file' in d else 'без вложения'
            text = (f"Проверьте заявку, {d['name']}.\n\n{d['type']} · {d['city']}\n"
                    f"Подбор — {', '.join(d['items'])}\nБюджет — {d['budget']}\n"
                    f"Связь — {contact}\nПроект — {file}\n\nПосле подтверждения заявка поступит менеджеру.")
            rows = [[CONFIRM], ['Отменить']]
        else:
            text = ('Менеджер получит запрос и сможет ответить в этом чате. ' + self.settings.hours(now)
                    + '\n\n' + PRIVACY + '\n' + self.settings.origin + '/privacy.html')
            rows = [[REQUEST]]
        return buttons((note+'\n\n' if note else '')+text, rows)

    def prepare(self, d, message, now):
        """Return a prompt, or None when a confirmed request is ready."""
        text = message.get('text','').strip()
        sender = message['from']
        stage = d.get('step',0)
        if text.split(' ',1)[0] == '/start' or text == RESET:
            d.clear()
        elif text in ('/cancel','Отменить') or (text == BACK and stage == 0):
            d.clear()
            return buttons('Черновик удалён. Вернуться к подбору можно в любое время.', [[RESET],[HELP]], navigation=False)
        elif text in (HELP,'/manager'):
            if stage != 8:d.update(previous=stage,step=8)
        elif text == BACK:
            if stage == 8:
                previous = d.pop('previous',0)
                if previous:d['step']=previous
                else:d.clear()
            elif stage <= 1:d.clear()
            else:d['step']=stage-1
        elif (not stage and text == AGREE) or (stage == 8 and text == REQUEST):
            d.setdefault('name', sender['first_name'].strip()[:120])
            d.setdefault('consent_at',dt.datetime.fromtimestamp(now,dt.UTC).isoformat())
            d.setdefault('items',[])
            d.setdefault('id','tg-'+secrets.token_hex(16))
            if stage == 8:return None
            d['step']=1
        elif stage == 1 and text in PROJECTS:
            d.update(type=text,step=2)
        elif stage == 2:
            item = text.removeprefix('✓ ')
            if text=='Далее' and d['items']:d['step']=3
            elif item in NEEDS:
                if item in d['items']:d['items'].remove(item)
                elif item == NEEDS[-1]:d['items']=[item]
                else:
                    d['items']=[x for x in d['items'] if x!=NEEDS[-1]]+[item]
            else:return self.prompt(d,now,'Выберите хотя бы одно направление.')
        elif stage == 3:
            if not text or len(text)>120 or text.startswith('/') or '\n' in text:
                return self.prompt(d,now,'Напишите название города одной строкой.')
            d.update(city=text,step=4)
        elif stage == 4 and text in BUDGETS:
            d.update(budget=text,step=5)
        elif stage == 5:
            if message.get('contact'):
                contact=message['contact']
                if contact.get('user_id')!=sender['id']:
                    return self.prompt(d,now,'Отправьте только собственный номер.')
                text=contact['phone_number']
            if text != USE_CHAT:
                if not (re.fullmatch(r'\+?[0-9]{5,15}',re.sub(r'[\s().-]','',text))
                        or re.fullmatch(r'@[\w.\-]{1,119}',text)) or len(text)>120:
                    return self.prompt(d,now,'Проверьте номер или выберите ответ в чате.')
            d.update(contact=text,step=6)
        elif stage == 6:
            if text == 'Пропустить':d.pop('file',None)
            elif text == 'Оставить вложение' and 'file' in d:pass
            else:
                file=attachment(message)
                if not file:return self.prompt(d,now,'Не удалось принять вложение. Проверьте формат и размер.')
                d['file']=file
            d['step']=7
        elif stage == 7 and text == CONFIRM:
            return None
        elif stage:
            return self.prompt(d,now,'Выберите один из вариантов на клавиатуре.')
        return self.prompt(d,now)

    def details(self,d,chat,support):
        # The bot can reply by an authenticated chat even without a public Telegram username.
        via_bot = support or d.get('contact') == USE_CHAT
        form = {
            'name':d['name'], 'consent':'yes','language':'ru',
            'id':'tg-help-'+secrets.token_hex(16) if support else d['id'],
            'source':'Telegram', 'page':'MATERIA /manager' if support else 'MATERIA /start',
            'city':d.get('city') or 'Город не уточнён',
            'contact':f'@telegram_{chat}' if via_bot else d['contact'],
            'type':'Вопрос менеджеру' if support else d['type'],
            'budget':'' if support else d['budget'],
            'items':json.dumps([] if support else d['items']),
            'comment':'Клиент попросил связаться в боте.' if support else ''
        }
        client_id, details = app.parse_lead(form)
        if via_bot:details['contact']='Ответить через бота MATERIA'
        details['consent']='Да, '+d['consent_at']+' · '+self.settings.origin+'/privacy.html'
        return client_id, details

    def save_lead(self, prepared, chat, upload, now):
        client_id, details = prepared
        created=dt.datetime.fromtimestamp(now,dt.UTC).isoformat(timespec='seconds')
        record=self.db.execute(
            'INSERT INTO leads(client_id,created,status,details,attachment) VALUES(?,?,?,?,?) '
            'ON CONFLICT(client_id) DO NOTHING RETURNING number',
            (client_id,created,app.STATES[0],json.dumps(details,ensure_ascii=False),upload.name if upload else None)
        ).fetchone()
        if not record:
            if upload:upload.unlink(missing_ok=True)
            return self.db.execute('SELECT number FROM leads WHERE client_id=?',(client_id,)).fetchone()[0]
        number=record[0]
        self.db.execute('INSERT INTO tg_links VALUES(?,?,?,?)',(number,self.bot,chat,now+90*DAY))
        return number

    def manager_reply(self, message, now):
        chat=message['chat']['id']
        if (chat != self.settings.manager or message['from']['id']!=self.settings.manager
                or message.get('forward_origin') or message.get('via_bot')):
            return
        match=re.fullmatch(r'/reply\s+([1-9][0-9]{0,14})\s+(.{1,3500})',message['text'].strip(),re.S)
        if not match:
            self.queue(chat,buttons('Формат сообщения — /reply 123 Текст ответа',navigation=False),now)
            return
        number, content=match.groups()
        row=self.db.execute('SELECT chat FROM tg_links WHERE lead=? AND bot=? AND expires>?',
                            (int(number),self.bot,now)).fetchone()
        if row:
            msg=buttons(f'Менеджер MATERIA · №{number}\n\n{content}',navigation=False)
            msg['protect_content']=True
            self.queue(row['chat'],msg,now)
            note=f'Ответ по заявке №{number} поставлен в очередь.'
        else:note='Нет активного чата для этого номера. Проверьте заявку в кабинете.'
        self.queue(chat,buttons(note,navigation=False),now)

    def checkpoint(self, update_id, now):
        # New update IDs can start from a random value after a week of inactivity.
        self.db.execute('INSERT OR REPLACE INTO tg_progress VALUES(?,?,?)',(self.bot,update_id+1,now+6*DAY))

    async def process(self, update, now=None):
        """Commit progress, draft changes, lead and queued response in one transaction."""
        now=int(time.time()) if now is None else now
        update_id=update['update_id']
        if update_id < self.offset(now):return
        msg=update.get('message') or {}
        chat=msg.get('chat',{})
        sender=msg.get('from',{})
        if (chat.get('type')!='private' or not sender.get('id') or sender['id']!=chat.get('id')
                or sender.get('is_bot') or not sender.get('first_name','').strip()):
            with self.db:self.checkpoint(update_id,now)
            return
        chat=chat['id']
        key=app.digest(f'{self.bot}:{chat}')
        if self.limited(key,'messages',120,now):
            with self.db:self.checkpoint(update_id,now)
            return
        if msg.get('text','').startswith('/id '):
            with self.db:self.checkpoint(update_id,now)
            return
        if msg.get('text','').startswith('/reply'):
            with self.db:
                self.manager_reply(msg,now)
                self.checkpoint(update_id,now)
            return
        d=self.draft(key,now)
        prompt=self.prepare(d,msg,now)
        upload=prepared=None
        support=d.get('step')==8
        if prompt is None:
            if self.limited(key,'confirmation',6,now):
                prompt=self.prompt(d,now,'Слишком много заявок. Повторите через 10 минут.')
            else:
                try:
                    prepared=self.details(d,chat,support)
                    if 'file' in d and not support:
                        upload=await self.api.upload(d['file'],self.settings)
                except (HTTPException,TelegramError,OSError):
                    if not support:d['step']=6
                    prepared=None
                    prompt=self.prompt(d,now,'Не удалось проверить вложение или данные. Заявка ещё не отправлена.')
        try:
            with self.db:
                if prepared:
                    number=self.save_lead(prepared,chat,upload,now)
                    note=f'Обращение №{number} принято. '+self.settings.hours(now)
                    if support and d.get('previous'):
                        d['step']=d.pop('previous')
                        prompt=self.prompt(d,now,note)
                    else:
                        d.clear()
                        prompt=buttons(note,[[RESET],[HELP]],navigation=False)
                if d:
                    self.db.execute('INSERT OR REPLACE INTO tg_drafts VALUES(?,?,?)',
                                    (key,json.dumps(d,ensure_ascii=False),now+DAY))
                else:self.db.execute('DELETE FROM tg_drafts WHERE key=?',(key,))
                self.queue(chat,prompt,now)
                self.checkpoint(update_id,now)
        except BaseException:
            if upload:upload.unlink(missing_ok=True)
            raise

    async def deliver_one(self, now):
        row=self.db.execute(
            'SELECT * FROM tg_outbox AS msg WHERE bot=? AND retry<=? AND expires>? '
            'AND NOT EXISTS (SELECT 1 FROM tg_outbox WHERE bot=msg.bot AND chat=msg.chat AND seq<msg.seq) '
            'ORDER BY seq LIMIT 1',(self.bot,now,now)).fetchone()
        if not row:return False
        try:
            await self.api.call('sendMessage',chat_id=row['chat'],**json.loads(row['payload']))
        except TelegramError as exc:
            if exc.code not in (400,403):
                delay=max(exc.after,min(300,2**min(8,row['attempts']+1)))
                with self.db:
                    self.db.execute('UPDATE tg_outbox SET attempts=attempts+1,retry=? WHERE seq=?',
                                    (now+delay,row['seq']))
                return True
            # A blocked bot must not keep resending messages to that account.
            if exc.code==403:
                with self.db:self.db.execute('DELETE FROM tg_outbox WHERE bot=? AND chat=?',(self.bot,row['chat']))
        with self.db:self.db.execute('DELETE FROM tg_outbox WHERE seq=?',(row['seq'],))
        return True

    async def deliver(self):
        while True:
            self.wake.clear()
            if await self.deliver_one(int(time.time())):continue
            with contextlib.suppress(TimeoutError):
                await asyncio.wait_for(self.wake.wait(),3)

    async def poll(self):
        while True:
            now=int(time.time())
            self.expire(now)
            try:
                batch=await self.api.call('getUpdates',offset=self.offset(now),timeout=24,
                                          allowed_updates=['message'],limit=30)
                for update in batch:await self.process(update)
            except TelegramError as exc:
                if exc.code in (401,404,409):
                    raise RuntimeError('Проверьте токен, webhook и наличие второго обработчика.') from None
                await asyncio.sleep(max(5,exc.after))


def identification(updates, command):
    for event in updates:
        msg=event.get('message',{})
        chat=msg.get('chat',{})
        sender=msg.get('from',{})
        if (chat.get('type')=='private' and chat.get('id')==sender.get('id')
                and not sender.get('is_bot') and msg.get('text')==command):
            return chat['id']
    return None


async def identify(api, username):
    """Read a one-time marker before the first launch. No outgoing messages or acknowledgments."""
    command='/id '+secrets.token_hex(12)
    print(f'Отправьте эту команду боту @{username} в личном чате в течение двух минут.',flush=True)
    print(command,flush=True)
    deadline=time.monotonic()+120
    while time.monotonic()<deadline:
        updates=await api.call('getUpdates',limit=100,timeout=8)
        account=identification(updates,command)
        if account:
            print(f'MATERIA_TELEGRAM_MANAGER_ID={account}',flush=True)
            print(f'MATERIA_TELEGRAM_CHAT_ID={account}',flush=True)
            return
        if len(updates)>=100:
            raise RuntimeError('Накопилось много сообщений. Проверьте очередь до привязки.')
        await asyncio.sleep(2)
    raise RuntimeError('Команда не получена вовремя. Повторите привязку.')


async def main():
    parser=argparse.ArgumentParser(description='Приём заявок MATERIA')
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--manager-id',action='store_true',help='Показать ID личного чата при первичной настройке')
    mode.add_argument('--check',action='store_true',help='Проверить локальные параметры без обращений к Telegram')
    args=parser.parse_args()
    token=os.environ.get('MATERIA_TELEGRAM_TOKEN','').strip()
    if not token:
        raise ValueError('Укажите MATERIA_TELEGRAM_TOKEN.')
    if not args.manager_id:
        settings=Settings.load()
        if not os.environ.get('MATERIA_TELEGRAM_CHAT_ID'):
            raise ValueError('Укажите MATERIA_TELEGRAM_CHAT_ID.')
        if args.check:
            if not shutil.which(settings.scanner):
                raise RuntimeError('Проверка файлов недоступна. Установите clamscan.')
            if not os.access(settings.home/'materia.sqlite3',os.R_OK|os.W_OK) or not os.access(settings.home/'uploads',os.W_OK):
                raise RuntimeError('Нужен доступ к базе и папке вложений.')
            print('Локальные параметры проверены. Подключение к Telegram не выполнялось.')
            return
    async with httpx.AsyncClient(timeout=45,trust_env=False,follow_redirects=False) as client:
        api=Telegram(client,token)
        if (await api.call('getWebhookInfo')).get('url'):
            raise RuntimeError('У бота активен webhook. Запуск опроса отменён.')
        bot=await api.call('getMe')
        if args.manager_id:
            await identify(api,bot['username'])
            return
        worker=Worker(settings,api,bot['id'])
        try:
            async with asyncio.TaskGroup() as group:
                group.create_task(worker.poll())
                group.create_task(worker.deliver())
        finally:worker.db.close()


if __name__ == '__main__':
    try:asyncio.run(main())
    except KeyboardInterrupt:pass
    except (ValueError, RuntimeError) as exc:
        print('Бот остановлен.',str(exc),file=sys.stderr)
        sys.exit(1)
    except Exception:
        # HTTP client exceptions can include token-bearing URLs. Do not print them.
        print('Бот остановлен. Проверьте настройки, доступ к Telegram и базе сайта.',file=sys.stderr)
        sys.exit(1)
