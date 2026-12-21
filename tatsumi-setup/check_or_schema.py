import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

db_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'

conn = sqlite3.connect(db_path)
cur = conn.cursor()

# Check table structure
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cur.fetchall()]
print(f"Tables: {tables}")

# Check columns
for t in tables:
    if t.startswith('gpkg_') or t == 'sqlite_sequence' or t == 'rtree_OR_Stations_geom':
        continue
    cur.execute(f"PRAGMA table_info({t})")
    cols = cur.fetchall()
    print(f"\n{t}:")
    for c in cols:
        print(f"  {c[1]} ({c[2]}) pk={c[5]}")
    
    # Count rows
    cur.execute(f"SELECT COUNT(*) FROM {t}")
    print(f"  Rows: {cur.fetchone()[0]}")
    
    # Sample row
    cur.execute(f"SELECT * FROM {t} LIMIT 1")
    sample = cur.fetchone()
    if sample:
        print(f"  Sample: {sample}")

conn.close()
