import sqlite3, sys
from shapely import from_wkb
sys.stdout.reconfigure(encoding='utf-8')

db = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
conn = sqlite3.connect(db)
cur = conn.cursor()

cur.execute('SELECT fid, name_en, geom FROM "OR Stations" WHERE fid IN (245, 287)')
for fid, name, geom in cur.fetchall():
    print(f'fid={fid} name={name} len={len(geom)}')
    print(f'  hex: {geom.hex()}')
    try:
        pt = from_wkb(geom)
        print(f'  parsed: {pt}')
    except Exception as e:
        print(f'  parse error: {e}')

conn.close()
