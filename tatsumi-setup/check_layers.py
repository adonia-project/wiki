import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

db = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
conn = sqlite3.connect(db)
cur = conn.cursor()

cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
print('All tables:', [r[0] for r in cur.fetchall()])

cur.execute('SELECT COUNT(*) FROM "OR Stations"')
print(f'Rows: {cur.fetchone()[0]}')

cur.execute('SELECT DISTINCT line_name FROM "OR Stations"')
print('Line names:', [r[0] for r in cur.fetchall()])

# Check for any NULL/empty names
cur.execute('SELECT COUNT(*) FROM "OR Stations" WHERE name_en IS NULL OR name_en = "" OR line_name IS NULL OR line_name = ""')
print(f'Null/empty: {cur.fetchone()[0]}')

conn.close()
