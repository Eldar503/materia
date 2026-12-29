"""Tests with a private temporary SQLite database and synthetic uploads only."""
import datetime as dt
import sqlite3
import stat
import tempfile
import unittest
from pathlib import Path

if __package__:
    from . import app, backup, bot
else:
    import app, backup, bot


class TestBackup(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.live, self.vault, self.target = [self.root/p for p in ('live','vault','restore')]
        self.live.mkdir(mode=0o700)
        (self.live/'uploads').mkdir(mode=0o700)
        self.file = self.live/'uploads'/('a'*48+'.pdf')
        self.file.write_bytes(b'%PDF-1.7 test')
        self.file.chmod(0o600)
        (self.file.parent/'orphan.pdf').write_bytes(b'not for backup')
        db = self.live/backup.DB
        self.conn = sqlite3.connect(db)
        self.addCleanup(self.conn.close)
        db.chmod(0o600)
        self.conn.execute('PRAGMA journal_mode=WAL')
        self.conn.executescript(app.SCHEMA+bot.BOT_SCHEMA)
        with self.conn as c:
            c.execute("INSERT INTO leads(client_id,created,status,details,attachment) VALUES('id','date','new','{}',?)",(self.file.name,))
            c.execute("INSERT INTO public_media(name,bytes) VALUES(?,?)",('test.png',bytes(range(256))*8192))
            c.executemany("INSERT INTO content(id,value) VALUES(?,?)", enumerate(('Русский','Қазақша','English'),1))
            c.execute("INSERT INTO sessions VALUES('SENSITIVE_SESSION','csrf','admin',4000000000)")
            c.execute("INSERT INTO limits VALUES('SENSITIVE_LIMIT',1,4000000000)")
            c.execute("INSERT INTO tg_drafts VALUES('key','SENSITIVE_DRAFT',4000000000)")
            c.execute("INSERT INTO tg_outbox(bot,chat,payload,expires) VALUES('b',1,'SENSITIVE_OUTBOX',4000000000)")
            c.execute("INSERT INTO tg_links VALUES(1,'b',1,4000000000)")
        self.day = dt.date(2026,12,29)

    def snap(self, offset=0):
        return backup.backup(self.live,self.vault,self.day+dt.timedelta(days=offset))

    def test_online_and_restore(self):
        snapshot = self.snap()
        self.assertEqual(backup.verify(snapshot)['day'],self.day.isoformat())
        backup.restore(snapshot, self.target)
        for folder in (self.target, snapshot):
            for path in (folder, *folder.rglob('*')):
                self.assertEqual(stat.S_IMODE(path.stat().st_mode),0o700 if path.is_dir() else 0o600)
            self.assertNotIn(b'SENSITIVE_', (folder/backup.DB).read_bytes())
            self.assertEqual(list((folder/'uploads').iterdir()), [folder/'uploads'/self.file.name])
            self.assertEqual((folder/'uploads'/self.file.name).read_bytes(),self.file.read_bytes())
        with backup.sqlite(self.target/backup.DB) as restored:
            for name in backup.PURGE:
                self.assertEqual(restored.execute('SELECT * FROM '+name).fetchall(),[])
                self.assertEqual(len(self.conn.execute('SELECT * FROM '+name).fetchall()),1)
            for name in ('leads','tg_links','content','public_media'):
                self.assertEqual(restored.execute('SELECT * FROM '+name).fetchall(),
                                 self.conn.execute('SELECT * FROM '+name).fetchall())

    def test_without_bot(self):
        with self.conn as db:
            for table in ('tg_drafts','tg_outbox','tg_progress','tg_links'):
                db.execute('DROP TABLE '+table)
        backup.restore(self.snap(), self.target)
        with backup.sqlite(self.target/backup.DB) as restored:
            self.assertEqual(restored.execute('SELECT value FROM content ORDER BY id').fetchall(),
                             [('Русский',),('Қазақша',),('English',)])
            self.assertFalse(restored.execute('SELECT * FROM sessions').fetchall())

    def test_retention(self):
        first = self.snap()
        marker = self.vault/'materia-1999-01-01'
        marker.mkdir()
        self.assertEqual(first,self.snap())
        newer=self.snap(29)
        self.assertTrue(first.is_dir())
        self.snap(30)
        self.assertFalse(first.exists())
        self.assertTrue(newer.is_dir())
        self.assertTrue(marker.is_dir())

    def test_invalid_files(self):
        self.file.unlink()
        with self.assertRaises(FileNotFoundError):
            self.snap()
        self.file.symlink_to(self.live/backup.DB)
        with self.assertRaises(backup.BackupError):
            self.snap()
        with self.conn:
            self.conn.execute("UPDATE leads SET attachment='../file.pdf'")
        with self.assertRaises(backup.BackupError):
            self.snap()
        self.assertEqual(list(self.vault.iterdir()),[])

    def test_permissions(self):
        self.file.chmod(0o644)
        with self.assertRaises(backup.BackupError):
            self.snap()
        with self.assertRaises(backup.BackupError):
            backup.location(backup.DEPLOY/'site')

    def test_no_overwrite(self):
        snapshot = self.snap()
        self.target.mkdir()
        for dest in (self.live, self.vault/'nested', self.target):
            with self.assertRaises(backup.BackupError):
                backup.restore(snapshot,dest)
        self.assertEqual(list(self.target.iterdir()),[])

    def test_corrupt_snapshot(self):
        snapshot=self.snap()
        (snapshot/'uploads'/self.file.name).write_bytes(b'corrupted')
        with self.assertRaises(backup.BackupError):
            backup.restore(snapshot,self.target)
        self.assertFalse(self.target.exists())
        with self.assertRaises(backup.BackupError):
            self.snap()
