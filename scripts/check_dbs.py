import sqlite3
from pathlib import Path

paths = [Path('database/sample.db'), Path('database/database/sample.db')]

for p in paths:
    print('Checking', p.resolve())
    if not p.exists():
        print('  Not found')
        continue
    try:
        conn = sqlite3.connect(p)
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cur.fetchall()
        print('  Tables:', tables)
        cur.close()
        conn.close()
    except Exception as e:
        print('  Error:', e)
