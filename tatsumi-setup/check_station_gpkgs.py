import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Check OR station GeoPackage
print("=== OR Stations v5c.gpkg ===")
conn = sqlite3.connect(f'{base}\\OR Railways\\OR Stations v5c.gpkg')
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'gpkg_%' AND name NOT LIKE 'rtree_%' AND name NOT LIKE 'sqlite_%'")
tables = [r[0] for r in cur.fetchall()]
print(f"Tables: {tables}")
for t in tables:
    cur.execute(f'PRAGMA table_info("{t}")')
    cols = [r[1] for r in cur.fetchall()]
    cur.execute(f'SELECT COUNT(*) FROM "{t}"')
    count = cur.fetchone()[0]
    print(f"  {t}: {count} rows, cols: {cols}")
    cur.execute(f'SELECT * FROM "{t}" LIMIT 3')
    for row in cur.fetchall():
        sample = []
        for i, c in enumerate(cols):
            v = row[i]
            if isinstance(v, bytes):
                sample.append(f'{c}=<blob {len(v)}>')
            else:
                sample.append(f'{c}={v}')
        print(f"    {sample}")
conn.close()

# Check Private station GeoPackage
print("\n=== Private Stations ===")
conn = sqlite3.connect(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'gpkg_%' AND name NOT LIKE 'rtree_%' AND name NOT LIKE 'sqlite_%'")
tables = [r[0] for r in cur.fetchall()]
print(f"Tables: {tables}")
for t in tables:
    cur.execute(f'PRAGMA table_info("{t}")')
    cols = [r[1] for r in cur.fetchall()]
    cur.execute(f'SELECT COUNT(*) FROM "{t}"')
    count = cur.fetchone()[0]
    print(f"  {t}: {count} rows, cols: {cols}")
    cur.execute(f'SELECT * FROM "{t}" LIMIT 3')
    for row in cur.fetchall():
        sample = []
        for i, c in enumerate(cols):
            v = row[i]
            if isinstance(v, bytes):
                sample.append(f'{c}=<blob {len(v)}>')
            else:
                sample.append(f'{c}={v}')
        print(f"    {sample}")
conn.close()
