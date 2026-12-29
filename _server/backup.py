"""Daily MATERIA snapshots. Run under the service account on a private Linux volume."""
import argparse
import contextlib
import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import stat
import tempfile
import time
from zoneinfo import ZoneInfo

DB = 'materia.sqlite3'
META = 'manifest.json'
FORMAT = 'materia-backup-v1'
PURGE = ('sessions', 'limits', 'tg_drafts', 'tg_outbox')
DEPLOY = Path(__file__).resolve().parents[1]
RETENTION = 30
NAME = re.compile(r'materia-(\d{4}-\d{2}-\d{2})')
FILE = re.compile(r'[a-zA-Z0-9_-]{1,128}\.(pdf|xlsx?|docx?|jpe?g|png|dwg|zip)', re.I)


class BackupError(ValueError):
    pass


def require(ok, reason):
    if not ok:
        raise BackupError(reason)


def location(raw):
    path = Path(raw).expanduser().absolute()
    require(path == path.resolve(), 'Use canonical paths without symlinks or ..')
    require(not path.is_relative_to(DEPLOY), 'Store private files outside the website checkout')
    return path


def separate(a, b):
    require(not a.is_relative_to(b) and not b.is_relative_to(a), 'Use separate directories')


def private(path, directory=False):
    attrs = path.lstat()
    kind = stat.S_ISDIR if directory else stat.S_ISREG
    require(kind(attrs.st_mode), 'Unexpected file type or symlink')
    require(attrs.st_uid == os.geteuid() and not attrs.st_mode & 0o077,
            'Private directories and files must belong to this account and have no group/other access')
    require(directory or attrs.st_nlink == 1, 'Hard links are not accepted')


def mkdir(path):
    path.mkdir(mode=0o700, exist_ok=True)
    private(path, directory=True)


def exclusive(path):
    fd = os.open(path, os.O_CREAT | os.O_WRONLY | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    return os.fdopen(fd, 'wb')


def directory_sync(path):
    fd = os.open(path, os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def copy_checked(source, target=None):
    private(source)
    digest = hashlib.sha256()
    with contextlib.ExitStack() as files:
        src = files.enter_context(os.fdopen(os.open(source, os.O_RDONLY | os.O_NOFOLLOW), 'rb'))
        dest = files.enter_context(exclusive(target)) if target else None
        while chunk := src.read(1024 * 1024):
            digest.update(chunk)
            if dest:
                dest.write(chunk)
        if dest:
            dest.flush()
            os.fsync(dest.fileno())
    return digest.hexdigest()


def sqlite(path, live=False):
    private(path)
    uri = path.as_uri()+'?mode=ro'+('' if live else '&immutable=1')
    return contextlib.closing(sqlite3.connect(uri, uri=True, timeout=10))


def tables(db):
    return {name for name, in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}


def capture(source, target):
    # First back up to RAM. Never publish a database containing browser sessions
    # or partially filled forms, even as a temporary backup file.
    with contextlib.closing(sqlite3.connect(':memory:')) as scratch:
        scratch.execute('PRAGMA temp_store=MEMORY')
        with sqlite(source, live=True) as db:
            deadline = time.monotonic() + 600

            def timeout(*_):
                require(time.monotonic() < deadline, 'Database backup timed out')

            db.backup(scratch, pages=256, progress=timeout)
        scratch.execute('PRAGMA trusted_schema=OFF')
        scratch.execute('PRAGMA secure_delete=ON')
        available = tables(scratch)
        with scratch:
            for name in PURGE:
                if name in available:
                    scratch.execute(f'DELETE FROM "{name}"')
            if 'tg_links' in available:
                scratch.execute('DELETE FROM tg_links WHERE expires <= ?', (int(time.time()),))
        scratch.execute('VACUUM')
        with exclusive(target):
            pass
        with contextlib.closing(sqlite3.connect(target)) as dest:
            scratch.backup(dest)
            dest.execute('PRAGMA journal_mode=DELETE')
        with target.open('rb') as f:
            os.fsync(f.fileno())


def inventory(dbfile):
    with sqlite(dbfile) as conn:
        conn.execute('PRAGMA trusted_schema=OFF')
        require(conn.execute('PRAGMA integrity_check').fetchall() == [('ok',)], 'SQLite integrity check failed')
        require(not conn.execute('PRAGMA foreign_key_check').fetchone(), 'Invalid database references')
        available = tables(conn)
        require({'leads', 'content', 'sessions'} <= available, 'Not a MATERIA database')
        for name in PURGE:
            if name in available:
                require(not conn.execute(f'SELECT 1 FROM "{name}" LIMIT 1').fetchone(), 'Private session or draft in snapshot')
        names = {row[0] for row in conn.execute('SELECT attachment FROM leads WHERE attachment IS NOT NULL')}
        require(all(isinstance(name, str) and FILE.fullmatch(name) for name in names), 'Unsafe attachment name')
        return names


def metadata(folder):
    private(folder, directory=True)
    private(folder / META)
    data = json.loads((folder / META).read_text(encoding='utf8'))
    require(isinstance(data, dict) and data.get('format') == FORMAT and isinstance(data.get('files'), dict),
            'Invalid manifest')
    require(isinstance(data.get('day'), str), 'Missing snapshot date')
    dt.date.fromisoformat(data['day'])
    return data


def verify(snapshot, staged=False):
    folder = location(snapshot)
    data = metadata(folder)
    if not staged:
        require(folder.name == 'materia-'+data['day'], 'Snapshot date mismatch')
    require({p.name for p in folder.iterdir()} == {DB, META, 'uploads'}, 'Unexpected snapshot contents')
    private(folder/'uploads', directory=True)
    require(copy_checked(folder/DB) == data['files'].get(DB), 'Database checksum mismatch')
    names = inventory(folder/DB)
    require({p.name for p in (folder/'uploads').iterdir()} == names, 'Files do not match database')
    require(set(data['files']) == {DB} | {'uploads/'+name for name in names}, 'Manifest does not match database')
    for name in names:
        key = 'uploads/'+name
        require(copy_checked(folder/key) == data['files'][key], 'Attachment checksum mismatch')
    return data


def expire(vault, today):
    for folder in vault.iterdir():
        match = NAME.fullmatch(folder.name)
        if not match or folder.is_symlink() or not folder.is_dir():
            continue
        try:
            age = (today - dt.date.fromisoformat(match[1])).days
        except ValueError:
            continue
        if age < RETENTION or not (folder/META).is_file():
            continue
        # Never delete unrelated or unverified directories, even if they have
        # the same date suffix. A damaged old copy requires operator review.
        try:
            if metadata(folder).get('format') != FORMAT:
                continue
        except (ValueError, OSError):
            continue
        verify(folder)
        shutil.rmtree(folder)
        directory_sync(vault)


def backup(data, destination, today=None):
    source, vault = location(data), location(destination)
    separate(source, vault)
    private(source, directory=True)
    private(source/'uploads', directory=True)
    mkdir(vault)
    today = today or dt.datetime.now(ZoneInfo('Asia/Almaty')).date()
    final = vault/('materia-'+today.isoformat())
    lock = os.open(vault, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if not os.path.lexists(final):
            work = Path(tempfile.mkdtemp(prefix='.pending-', dir=vault))
            try:
                mkdir(work/'uploads')
                capture(source/DB, work/DB)
                checks = {DB: copy_checked(work/DB)}
                for name in sorted(inventory(work/DB)):
                    key = 'uploads/'+name
                    checks[key] = copy_checked(source/key, work/key)
                record = {'day':today.isoformat(), 'format':FORMAT, 'files':checks}
                with exclusive(work/META) as meta:
                    meta.write(json.dumps(record, sort_keys=True).encode())
                    meta.flush()
                    os.fsync(meta.fileno())
                directory_sync(work/'uploads')
                directory_sync(work)
                verify(work, staged=True)
                work.rename(final)
                directory_sync(vault)
            finally:
                if work.exists():
                    shutil.rmtree(work)
        else:
            verify(final)
        expire(vault, today)
    finally:
        os.close(lock)
    return final


def restore(snapshot, destination):
    folder, target = location(snapshot), location(destination)
    separate(folder.parent, target)
    require(not os.path.lexists(target), 'Choose a new, non-existent restore directory')
    manifest = verify(folder)
    # mkdir is exclusive. Never touch an existing data directory, even if empty.
    target.mkdir(mode=0o700)
    try:
        mkdir(target/'uploads')
        for key, checksum in manifest['files'].items():
            require(copy_checked(folder/key, target/key) == checksum, 'Source changed during restore')
        require(inventory(target/DB) == {p.name for p in (target/'uploads').iterdir()},
                'Restored database and attachments differ')
        directory_sync(target/'uploads')
        directory_sync(target)
        directory_sync(target.parent)
    except BaseException:
        shutil.rmtree(target)
        raise
    return target


def main():
    os.umask(0o077)
    cli = argparse.ArgumentParser(description=__doc__)
    cmds = cli.add_subparsers(dest='command', required=True)
    create = cmds.add_parser('backup')
    create.add_argument('--data', default=os.environ.get('MATERIA_DATA', '~/.local/share/materia'))
    create.add_argument('--vault', required=True)
    cmds.add_parser('verify').add_argument('snapshot')
    recover = cmds.add_parser('restore')
    recover.add_argument('snapshot')
    recover.add_argument('--into', required=True)
    args = cli.parse_args()
    try:
        if args.command == 'backup':
            print(backup(args.data, args.vault))
        elif args.command == 'restore':
            print(restore(args.snapshot, args.into))
        else:
            print('Verified', verify(args.snapshot)['day'])
    except (OSError, sqlite3.Error, ValueError) as exc:
        cli.exit(1, f'Backup operation failed: {exc}\n')


if __name__ == '__main__':
    main()
