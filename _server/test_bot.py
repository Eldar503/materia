"""Isolated bot and website integration tests. HTTP and ClamAV are mocked."""
import asyncio
import datetime as dt
import json
import os
import re
import secrets
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import httpx

if __package__:
    from . import bot, app
else:
    import bot, app


class TestBot(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.home=Path(self.enterContext(tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent)))
        self.manager=901
        self.chat=4321
        self.now=int(dt.datetime(2026,12,26,7,tzinfo=dt.UTC).timestamp())
        self.last=0
        self.http=[]
        self.buffer=b'%PDF-1.7\nlocal test payload'
        self.failure=None
        self.replies=[]
        self.key=secrets.token_bytes(20)
        self.env={
            'MATERIA_ADMIN_TOTP':app.base64.b32encode(self.key).decode(),
            'MATERIA_ADMIN_PASSWORD':secrets.token_urlsafe(32),
            'MATERIA_TELEGRAM_MANAGER_ID':str(self.manager),
            'MATERIA_TELEGRAM_CHAT_ID':str(self.manager),
            'MATERIA_TELEGRAM_TOKEN':'fake-test-placeholder',
            'MATERIA_ORIGIN':'https://materia.example',
            'MATERIA_SCANNER':'mock-scanner',
            'MATERIA_DATA':str(self.home)
        }
        self.enterContext(patch.dict(os.environ,self.env,clear=True))
        self.site=app.create_app()
        self.settings=bot.Settings.load()
        self.transport=httpx.MockTransport(self.handle)
        self.client=await self.enterAsyncContext(httpx.AsyncClient(transport=self.transport))
        self.api=bot.Telegram(self.client,self.env['MATERIA_TELEGRAM_TOKEN'])
        self.worker=bot.Worker(self.settings,self.api,5000)
        self.db=self.worker.db
        self.addCleanup(self.db.close)
        self.scan=self.enterContext(patch.object(app.subprocess,'run',return_value=SimpleNamespace(returncode=0)))

    def handle(self,request):
        method=request.url.path.split('/')[-1]
        self.http.append(method)
        if self.failure:
            failure=self.failure
            self.failure=None
            return httpx.Response(failure,json={'ok':False,'error_code':failure,'parameters':{'retry_after':15}})
        if method=='getFile':
            obj={'file_path':'documents/test.pdf','file_size':len(self.buffer)}
        elif method=='test.pdf':
            return httpx.Response(200,content=self.buffer)
        elif method=='sendMessage':
            self.replies.append(json.loads(request.content))
            obj={'message_id':900}
        else:
            raise AssertionError('Unexpected API call')
        return httpx.Response(200,json={'ok':True,'result':obj})

    async def incoming(self,text='',chat=None,kind='private',**fields):
        chat=chat or self.chat
        self.last+=1
        event={'update_id':self.last,'message':{'from':{'id':chat,'first_name':'Тест'},
            'chat':{'id':chat,'type':kind},'text':text,**fields}}
        await self.worker.process(event,self.now)
        return event

    def last_text(self):
        msg=self.db.execute('SELECT payload FROM tg_outbox ORDER BY seq DESC LIMIT 1').fetchone()
        return json.loads(msg[0])['text']

    async def to_contact(self):
        for msg in ('/start',bot.AGREE,bot.PROJECTS[1],'Мебель','Отделка','Далее','Алматы',bot.BUDGETS[1]):
            await self.incoming(msg)

    def count(self):
        return self.db.execute('SELECT count(*) FROM leads').fetchone()[0]

    def test_manager_identification(self):
        marker='/id local-only'
        msg={'from':{'id':self.manager},'text':marker,'chat':{'id':self.manager,'type':'private'}}
        self.assertEqual(bot.identification([{'message':msg}],marker),self.manager)
        self.assertIsNone(bot.identification([{'message':msg}],'/id wrong'))
        msg['chat']['type']='group'
        self.assertIsNone(bot.identification([{'message':msg}],marker))

    async def test_poll_checkpoint_and_duplicate_update(self):
        batch=[]
        async def feed(request):
            params=json.loads(request.content)
            batch.append(params)
            self.assertTrue(request.url.path.endswith('/getUpdates'))
            if len(batch)>1:
                return httpx.Response(409,json={'ok':False,'error_code':409})
            event={'update_id':900,'message':{'chat':{'id':self.chat,'type':'private'},
                   'from':{'id':self.chat,'first_name':'Проверка'},'text':'/start'}}
            return httpx.Response(200,json={'ok':True,'result':[event,event]})
        async with httpx.AsyncClient(transport=httpx.MockTransport(feed)) as client:
            self.worker.api=bot.Telegram(client,'local-test')
            with self.assertRaises(RuntimeError):
                await self.worker.poll()
        self.assertEqual([p['offset'] for p in batch],[0,901])
        self.assertEqual(self.db.execute('SELECT count(*) FROM tg_outbox').fetchone()[0],1)

    async def test_private_consent_and_navigation(self):
        await self.incoming('/start',kind='group')
        self.assertEqual(self.db.execute('SELECT count(*) FROM tg_outbox').fetchone()[0],0)
        await self.incoming('/start')
        self.assertIn('https://materia.example/privacy.html',self.last_text())
        await self.incoming(bot.PROJECTS[0])
        self.assertEqual(self.db.execute('SELECT count(*) FROM tg_drafts').fetchone()[0],0)
        await self.incoming(bot.AGREE)
        await self.incoming(bot.PROJECTS[0])
        await self.incoming(bot.BACK)
        self.assertIn('Какой у вас проект',self.last_text())
        await self.incoming('/cancel')
        self.assertEqual(self.db.execute('SELECT count(*) FROM tg_drafts').fetchone()[0],0)
        self.assertEqual(self.count(),0)

    async def test_contact_file_replay_and_website(self):
        await self.to_contact()
        self.assertIn('request_contact',self.db.execute('SELECT payload FROM tg_outbox ORDER BY seq DESC LIMIT 1').fetchone()[0])
        await self.incoming(contact={'user_id':999,'phone_number':'+70000000000'})
        self.assertIn('собственный',self.last_text())
        await self.incoming(contact={'user_id':self.chat,'phone_number':'+70000000000'})
        await self.incoming(document={'file_name':'../../demo.pdf','file_id':'test','file_size':len(self.buffer)})
        self.assertEqual(self.http,[])
        self.assertEqual(self.count(),0)
        self.assertNotIn('+70000000000',self.last_text())
        event=await self.incoming(bot.CONFIRM)
        self.assertIn('№1',self.last_text())
        await self.worker.process(event,self.now)
        await self.incoming(bot.CONFIRM)
        self.assertEqual(self.count(),1)
        self.assertEqual(self.http,['getFile','test.pdf'])
        self.scan.assert_called_once()
        lead=self.db.execute('SELECT * FROM leads').fetchone()
        details=json.loads(lead['details'])
        self.assertEqual((lead['notified'],lead['status']),(0,app.STATES[0]))
        self.assertEqual(details['source'],'Telegram')
        self.assertEqual(details['items'],['Мебель','Отделка'])
        self.assertEqual(details['contact'],'+70000000000')
        self.assertEqual(details['city'],'Алматы')
        self.assertRegex(lead['attachment'],r'^[a-f0-9]{48}\.pdf$')
        self.assertEqual((self.home/'uploads'/lead['attachment']).read_bytes(),self.buffer)

        # The same ASGI admin views and files must work for Telegram and website leads.
        async with httpx.AsyncClient(base_url=self.settings.origin,transport=httpx.ASGITransport(app=self.site),
                                    headers={'origin':self.settings.origin}) as browser:
            self.assertEqual((await browser.get('/admin/leads/1/file')).status_code,303)
            login=await browser.get('/admin/login')
            csrf=re.search('name="csrf" value="([^"]+)"',login.text)[1]
            self.assertEqual((await browser.post('/admin/login',data={'csrf':csrf,'otp':app.TOTP(self.key,6,app.SHA1(),30).generate(int(app.time.time())).decode(),'password':self.env['MATERIA_ADMIN_PASSWORD']})).status_code,303)
            page=await browser.get('/admin/leads/1')
            self.assertIn('Алматы',page.text)
            self.assertIn('Telegram',page.text)
            self.assertEqual((await browser.get('/admin/leads/1/file')).content,self.buffer)

    async def test_queue_and_notification_privacy(self):
        await self.to_contact()
        for msg in (bot.USE_CHAT,'Пропустить',bot.CONFIRM):await self.incoming(msg)
        mock=httpx.AsyncClient(transport=self.transport)
        with patch.object(app.httpx,'AsyncClient',return_value=mock):
            async with self.site.router.lifespan_context(self.site):
                for _ in range(100):
                    await asyncio.sleep(.01)
                    if self.replies:break
        self.assertEqual(self.replies[0]['text'],'MATERIA №1\nhttps://materia.example/admin/leads/1')
        self.assertEqual(self.db.execute('SELECT notified FROM leads').fetchone()[0],1)
        self.assertNotIn('Алматы',json.dumps(self.replies,ensure_ascii=False))
        self.assertNotIn(str(self.chat),json.dumps(self.replies))
        self.failure=429
        self.assertTrue(await self.worker.deliver_one(self.now))
        self.assertFalse(await self.worker.deliver_one(self.now+12))
        self.assertTrue(await self.worker.deliver_one(self.now+16))
        self.assertIn('Здравствуйте',self.replies[-1]['text'])

    async def test_optional_photo_validation(self):
        await self.to_contact()
        await self.incoming('@test_chat')
        await self.incoming(document={'file_name':'x.pdf','file_id':'test','file_size':bot.FILE_LIMIT+1})
        self.assertIn('формат',self.last_text())
        await self.incoming(photo=[{'file_id':'jpeg'}])
        await self.incoming(bot.CONFIRM)
        self.assertIn('не отправлена',self.last_text())
        self.assertEqual(self.count(),0)
        self.buffer=b'\xff\xd8\xff\x00photo'
        self.scan.return_value=SimpleNamespace(returncode=1)
        await self.incoming('Оставить вложение')
        await self.incoming(bot.CONFIRM)
        self.assertEqual(self.count(),0)
        self.assertFalse(list((self.home/'uploads').iterdir()))
        self.scan.return_value=SimpleNamespace(returncode=0)
        await self.incoming('Оставить вложение')
        await self.incoming(bot.CONFIRM)
        self.assertEqual(self.count(),1)
        self.assertEqual(len(list((self.home/'uploads').glob('*.jpg'))),1)

    async def test_manager_private_relay_and_expiry(self):
        await self.incoming(bot.HELP)
        self.assertIn('28.12',self.last_text())
        self.assertEqual(self.count(),0)
        await self.incoming(bot.REQUEST)
        self.assertEqual(self.count(),1)
        self.assertIn('09:00',self.last_text())
        await self.incoming('/reply 1 чужое сообщение',chat=100)
        await self.incoming('/reply 1 из группы',chat=self.manager,kind='group')
        await self.incoming('/reply 1 ответ менеджера',chat=self.manager)
        while await self.worker.deliver_one(self.now):pass
        text=[m['text'] for m in self.replies if m['chat_id']==self.chat]
        self.assertEqual([m for m in text if 'Менеджер MATERIA' in m],['Менеджер MATERIA · №1\n\nответ менеджера'])
        self.worker.expire(self.now+91*bot.DAY)
        self.assertEqual(self.db.execute('SELECT count(*) FROM tg_links').fetchone()[0],0)
        self.assertEqual(self.count(),1)

    async def test_restart_back_and_continue_after_manager(self):
        await self.to_contact()
        await self.incoming(bot.HELP)
        await self.incoming(bot.REQUEST)
        self.assertEqual(self.count(),1)
        self.assertIn('Как с вами связаться',self.last_text())
        second=bot.Worker(self.settings,self.api,5000)
        self.addCleanup(second.db.close)
        self.worker=second
        for value in (bot.USE_CHAT,'Пропустить',bot.BACK,'Пропустить',bot.CONFIRM):
            await self.incoming(value)
        self.assertEqual(self.count(),2)
        self.assertIn('№2',self.last_text())
        self.assertEqual(self.db.execute('SELECT count(*) FROM tg_drafts').fetchone()[0],0)

if __name__ == '__main__':unittest.main()
