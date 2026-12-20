"""Local SQLite application tracker for the Remotive notebook shortlist."""
import argparse
import csv
import sqlite3
from contextlib import closing
from pathlib import Path
from urllib.parse import urlsplit

STATUSES = ('saved', 'applied', 'interview', 'offer', 'rejected', 'withdrawn')
DEFAULT_DB = Path.home() / '.remote-tech-job-tracker' / 'applications.sqlite3'


def connect(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys = ON')
    db.executescript('''
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY, url TEXT NOT NULL UNIQUE,
            title TEXT NOT NULL, company TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('saved','applied','interview','offer','rejected','withdrawn')),
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY, application_id INTEGER NOT NULL REFERENCES applications(id),
            status TEXT NOT NULL, changed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
    ''')
    return db


def add(db, url, title, company):
    url, title, company = (value.strip() for value in (url, title, company))
    address = urlsplit(url)
    if address.scheme != 'https' or not address.hostname or address.username or address.password:
        raise ValueError('Provide a valid HTTPS job URL without credentials.')
    if not title or not company:
        raise ValueError('Title and company are required.')
    with db:
        result = db.execute('INSERT INTO applications(url,title,company,status) VALUES (?,?,?,?) ON CONFLICT(url) DO NOTHING', (url, title, company, 'saved'))
        if result.rowcount:
            db.execute('INSERT INTO history(application_id,status) VALUES (?,?)', (result.lastrowid, 'saved'))
            return result.lastrowid, True
        return db.execute('SELECT id FROM applications WHERE url=?', (url,)).fetchone()['id'], False


def save_from_csv(db, path, url):
    with open(path, encoding='utf-8-sig', newline='') as file:
        reader = csv.DictReader(file)
        if not {'listing_url', 'title', 'company'}.issubset(reader.fieldnames or []):
            raise ValueError('Expected a notebook shortlist with listing_url, title and company columns.')
        for row in reader:
            if row['listing_url'] == url:
                return add(db, url, row['title'] or '', row['company'] or '')
    raise ValueError('URL not found in shortlist.')


def set_status(db, application_id, status):
    if status not in STATUSES:
        raise ValueError('Unknown application status.')
    with db:
        # Acquire a write lock before reading to keep history and state consistent.
        db.execute('BEGIN IMMEDIATE')
        row = db.execute('SELECT status FROM applications WHERE id=?', (application_id,)).fetchone()
        if row is None:
            raise ValueError('Application ID not found.')
        if row['status'] == status:
            return False
        db.execute('UPDATE applications SET status=?, updated_at=CURRENT_TIMESTAMP WHERE id=?', (status, application_id))
        db.execute('INSERT INTO history(application_id,status) VALUES (?,?)', (application_id, status))
        return True


def list_applications(db, status=None):
    return db.execute('SELECT * FROM applications WHERE (? IS NULL OR status=?) ORDER BY updated_at DESC, id DESC', (status, status)).fetchall()


def history(db, application_id):
    return db.execute('SELECT status, changed_at FROM history WHERE application_id=? ORDER BY id', (application_id,)).fetchall()


def spreadsheet_safe(value):
    if isinstance(value, str) and (value.lstrip().startswith(('=', '+', '-', '@')) or value.startswith(('\t', '\r', '\n'))):
        return "'" + value
    return value


def export(db, path):
    columns = ('id', 'url', 'title', 'company', 'status', 'updated_at')
    with open(path, 'x', encoding='utf-8-sig', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(columns)
        for row in list_applications(db):
            writer.writerow([spreadsheet_safe(row[column]) for column in columns])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db', type=Path, default=DEFAULT_DB)
    commands = parser.add_subparsers(dest='command', required=True)
    p = commands.add_parser('add'); p.add_argument('url'); p.add_argument('title'); p.add_argument('company')
    p = commands.add_parser('save'); p.add_argument('csv', type=Path); p.add_argument('url')
    p = commands.add_parser('status'); p.add_argument('id', type=int); p.add_argument('status', choices=STATUSES)
    p = commands.add_parser('list'); p.add_argument('--status', choices=STATUSES)
    p = commands.add_parser('history'); p.add_argument('id', type=int)
    p = commands.add_parser('export'); p.add_argument('csv', type=Path)
    commands.add_parser('summary')
    args = parser.parse_args(argv)
    try:
        with closing(connect(args.db)) as db:
            if args.command in ('add', 'save'):
                app_id, created = add(db, args.url, args.title, args.company) if args.command == 'add' else save_from_csv(db, args.csv, args.url)
                print(f'{"Saved" if created else "Already tracked"}: #{app_id}')
            elif args.command == 'status':
                print('Updated.' if set_status(db, args.id, args.status) else 'Status unchanged.')
            elif args.command == 'list':
                for row in list_applications(db, args.status):
                    print(f"#{row['id']} | {row['status']} | {row['title']} | {row['company']} | {row['url']}")
            elif args.command == 'history':
                for row in history(db, args.id):
                    print(f"{row['changed_at']} UTC | {row['status']}")
            elif args.command == 'summary':
                counts = dict(db.execute('SELECT status, COUNT(*) FROM applications GROUP BY status').fetchall())
                for status in STATUSES:
                    print(f'{status}: {counts.get(status, 0)}')
            elif args.command == 'export':
                export(db, args.csv)
                print(f'Exported to {args.csv}')
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.exit(1, f'Error: {error}\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
