"""Exercise staff editing and public content delivery in a disposable installation."""
from base64 import b64decode
from copy import deepcopy
from html import unescape
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import tempfile
import unittest
from unittest.mock import patch

from starlette.testclient import TestClient

if __package__:
    from . import app
else:
    import app


# Fixed 1×1 PNG fixture.
PNG = b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=')
ORIGIN = 'http://127.0.0.1:8000'


class TestEditor(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.site, self.private = root/'site', root/'private'
        for locale in ('', 'kk', 'en'):
            target = self.site/locale
            target.mkdir()
            shutil.copyfile(app.SITE/locale/'content.json', target/'content.json')
        self.admin, self.manager = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
        env = dict(MATERIA_ADMIN_PASSWORD=self.admin, MATERIA_MANAGER_PASSWORD=self.manager,
                   MATERIA_ADMIN_TOTP='', MATERIA_MANAGER_TOTP='', MATERIA_ORIGIN=ORIGIN,
                   MATERIA_DATA=str(self.private), MATERIA_SCANNER='',
                   MATERIA_TELEGRAM_CHAT_ID='', MATERIA_TELEGRAM_TOKEN='')
        with patch.dict(os.environ, env):
            server = app.create_app(self.site)
        self.client = self.enterContext(TestClient(server, base_url=ORIGIN,
                                        headers={'Origin':ORIGIN}, follow_redirects=False))

    def login(self, manager=False):
        page = self.client.get('/admin/login')
        def get_csrf(page):
            return re.search(r'name="csrf" value="([^"]+)"', page.text)[1]
        data = {'password':self.manager if manager else self.admin, 'csrf':get_csrf(page)}
        self.assertEqual(self.client.post('/admin/login', data=data).status_code, 303)
        dashboard = self.client.get('/admin')
        self.assertEqual(dashboard.status_code, 200)
        self.csrf = get_csrf(dashboard)

    def public(self, lang):
        page = self.client.get('/api/content?lang='+lang)
        self.assertEqual(page.status_code, 200)
        return page.json()

    def edit(self, lang):
        page = self.client.get('/admin/content?lang='+lang)
        self.assertEqual(page.status_code, 200)
        self.assertIn('data-locale="'+lang+'"', page.text)
        revision = re.search(r'name="revision"[^>]*value="([^"]+)"', page.text)[1]
        raw = unescape(re.search(r'<textarea[^>]+name="content"[^>]*>(.*?)</textarea>', page.text, re.S)[1])
        value = json.loads(raw)
        self.assertEqual(value, self.public(lang))
        return value, revision

    def save(self, lang, value, revision, expected=303):
        raw = json.dumps(value, ensure_ascii=False) if not isinstance(value, str) else value
        response = self.client.post('/admin/content?lang='+lang,
                                    data={'csrf':self.csrf, 'content':raw, 'revision':revision})
        self.assertEqual(response.status_code, expected)
        if expected == 303:
            self.assertIn('saved=1', response.headers['location'])
            if lang != 'ru':
                self.assertIn('lang='+lang, response.headers['location'])

    def upload(self, data=PNG, name='photo.png', token=None):
        return self.client.post('/admin/photo', files={'photo':(name, data, 'image/png')},
                                headers={'X-CSRF':self.csrf if token is None else token})

    def test_localized_catalog_and_portfolio(self):
        self.login()
        script = self.client.get('/admin/editor.js')
        self.assertEqual(script.status_code, 200)
        self.assertIn('/admin/photo', script.text)
        original = self.public('ru')
        expected = {}
        for lang, title, city, product in (('kk','Жаңа жоба','Алматы','Бұрыштық диван'),
                                           ('en','New project','Almaty','Corner sofa')):
            with self.subTest(lang=lang):
                value, revision = self.edit(lang)
                self.assertNotEqual(value['intro'], original['intro'])
                cat = value['categories'][0]
                item_id = cat['id']+'-'+str(len(cat['items']))
                cat['items'].append(product)
                value['specs'][item_id] = dict(description=product, image=cat['image'],
                    material='Oak', size='200 cm', minimum='1', period='20')
                value['projects'].append(dict(id='test-project', title=title, image=cat['image'],
                    city=city, task=product, result=title, duration='20', volume='1'))
                value['contacts']['address'] = city
                self.save(lang, value, revision)
                expected[lang] = value
                self.assertEqual(self.edit(lang)[0], value)
                runtime = self.client.get('/api/runtime.js?lang='+lang)
                self.assertEqual(runtime.status_code, 200)
                self.assertEqual(json.loads(runtime.text.split('window.MATERIA_LIVE=',1)[1].rstrip(';')), value)
        self.assertEqual(self.public('ru'), original)
        for lang in expected:
            self.assertEqual(self.public(lang), expected[lang])

    def test_shared_settings_and_conflicts(self):
        self.login()
        for lang in ('kk','en'):
            value, revision = self.edit(lang)
            value['contacts']['address'] = 'Local '+lang
            self.save(lang, value, revision)
        ru, old = self.edit('ru')
        ru['contacts'].update(phone='+7 000 000 00 00', email='editor@example.com',
                              telegram='https://t.me/example', address='Общий офис')
        ru.update(fact20='23', fact16='17', fact400='420', fact2='4',
                  analyticsId='G-TEST123', metrikaId='123456')
        self.save('ru', ru, old)
        self.save('ru', {**ru, 'intro':'Stale update'}, old, 409)
        self.assertEqual(self.public('ru'), ru)
        for lang in ('kk','en'):
            local = self.public(lang)
            self.assertEqual(local['contacts']['address'], 'Local '+lang)
            for key in ('phone','email','telegram'):
                self.assertEqual(local['contacts'][key], ru['contacts'][key])
            for key in ('fact20','fact16','fact400','fact2','analyticsId','metrikaId'):
                self.assertEqual(local[key],ru[key])

    def test_upload_publish_and_read_as_guest(self):
        self.login()
        response = self.upload()
        self.assertEqual(response.status_code, 201)
        url = response.json()['url']
        self.assertRegex(url, r'^media/[a-z0-9_-]+\.png$')
        en, revision = self.edit('en')
        en['caseImage'] = url
        self.save('en', en, revision)
        self.assertEqual(list((self.private/'uploads').iterdir()), [])
        self.client.cookies.clear()
        self.assertEqual(self.client.get('/admin/content?lang=en').status_code, 303)
        image = self.client.get('/'+self.public('en')['caseImage'])
        self.assertEqual(image.status_code, 200)
        self.assertEqual(image.content, PNG)
        self.assertEqual(image.headers['content-type'], 'image/png')

    def test_manager(self):
        self.login(manager=True)
        self.assertEqual(self.client.get('/admin/content?lang=kk').status_code, 403)
        self.assertEqual(self.client.get('/admin/editor.js').status_code, 403)
        self.assertEqual(self.upload().status_code, 403)
        en = self.public('en')
        self.save('en', {**en,'intro':'Test'}, '', 403)
        self.assertEqual(self.public('en'),en)

    def test_invalid_photo(self):
        self.login()
        self.assertEqual(self.upload(token='').status_code, 403)
        for data, name in ((b'', 'blank.png'), (PNG[:8], 'broken.png'), (PNG, 'test.txt')):
            with self.subTest(name=name):
                self.assertEqual(self.upload(data, name).status_code, 422)
        self.assertEqual(list((self.private/'uploads').iterdir()), [])

    def test_invalid_content(self):
        self.login()
        self.assertEqual(self.client.get('/admin/content?lang=de').status_code, 404)
        self.assertEqual(self.client.get('/api/content?lang=de').status_code, 404)
        original, revision = self.edit('kk')
        for key, bad in (('intro','  '),('tourTitle',''),('fact20','-1'),('categories',[]),
                         ('analyticsId','test'),('metrikaId','text'),('projects',[{'id':'bad'}])):
            with self.subTest(key=key):
                self.save('kk',{**original,key:bad},revision,422)
        invalid = deepcopy(original)
        invalid['categories'][0]['items'][0] = ' '
        self.save('kk',invalid,revision,422)
        invalid = deepcopy(original)
        invalid['categories'][0]['items'].append(invalid['categories'][0]['items'][0])
        self.save('kk',invalid,revision,422)
        project = dict(id='same', title='Test', image='assets/project.jpg', city='City',
                       task='Task', result='Result')
        self.save('kk',{**original,'projects':[project,project]},revision,422)
        self.save('kk',{**original,'projects':[{**project,'task':' '}]},revision,422)
        self.save('kk',{**original,'specs':{'sofas-0':{'image':'not-a-photo'}}},revision,422)
        for raw in ('', '{', '{}'):
            self.save('kk',raw,revision,422)
        self.assertEqual(self.public('kk'),original)

    def test_required_text_and_references(self):
        self.login()
        original, revision = self.edit('ru')
        for field in ('description','tips'):
            with self.subTest(field=field):
                invalid = deepcopy(original)
                invalid['categories'][0][field] = '  '
                self.save('ru', invalid, revision, 422)
        for field in ('author','quote'):
            with self.subTest(field=field):
                review = {'author':'Клиент','quote':'Отзыв',field:' '}
                self.save('ru', {**original, 'reviews':[review]}, revision, 422)
        for phone in ('...', '123', '+1234567890123456'):
            with self.subTest(phone=phone):
                contacts = {**original['contacts'], 'phone':phone}
                self.save('ru', {**original, 'contacts':contacts}, revision, 422)
        for key in ('unknown-900', 'sofas-9999'):
            with self.subTest(key=key):
                specs = {key:{'description':'Test'}}
                self.save('ru', {**original, 'specs':specs}, revision, 422)
        self.assertEqual(self.public('ru'), original)
