import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

db = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
conn = sqlite3.connect(db)
cur = conn.cursor()

cur.execute('SELECT COUNT(*) FROM "OR Stations"')
print(f'Total rows: {cur.fetchone()[0]}')

cur.execute('SELECT DISTINCT line_name FROM "OR Stations"')
print('Lines:')
for r in cur.fetchall():
    cur2 = conn.cursor()
    cur2.execute('SELECT COUNT(*) FROM "OR Stations" WHERE line_name = ?', (r[0],))
    cnt = cur2.fetchone()[0]
    print(f'  {r[0]}: {cnt} stations')

# Check for new stations
cur.execute('SELECT name_en, line_name, sequence FROM "OR Stations" WHERE line_name LIKE "%Fukushima - Shinagawa%" ORDER BY sequence')
rows = cur.fetchall()
print(f'\nFukushima-Shinagawa line: {len(rows)} stations')
for r in rows:
    print(f'  seq={r[2]}  {r[0]}')

# Check last 10 fids
cur.execute('SELECT fid, name_en, line_name FROM "OR Stations" ORDER BY fid DESC LIMIT 10')
print('\nLast 10 fids:')
for r in cur.fetchall():
    print(f'  fid={r[0]}  {r[1]}  {r[2]}')

conn.close()
