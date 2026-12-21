import sqlite3, sys
from shapely import from_wkb
sys.stdout.reconfigure(encoding='utf-8')

db = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
conn = sqlite3.connect(db)
cur = conn.cursor()

cur.execute('SELECT fid, name_en, geom FROM "OR Stations" WHERE line_name LIKE "%Fukushima - Shinagawa%" LIMIT 3')
for fid, name, geom in cur.fetchall():
    print(f'fid={fid} name={name} geom_len={len(geom) if geom else 0}')
    if geom:
        print(f'  bytes: {geom.hex()}')
        try:
            pt = from_wkb(geom)
            print(f'  parsed: {pt}')
        except Exception as e:
            print(f'  parse error: {e}')
            print(f'  first bytes: {list(geom[:10])}')

# Compare with existing valid geometry
cur.execute('SELECT fid, name_en, geom FROM "OR Stations" WHERE name_en = "Fukushima" AND line_name = "OR Nishi-Harujima Main Line" LIMIT 1')
for fid, name, geom in cur.fetchall():
    print(f'\nExisting fid={fid} name={name} geom_len={len(geom)}')
    print(f'  bytes: {geom.hex()[:50]}')
    pt = from_wkb(geom)
    print(f'  parsed: {pt}')

conn.close()
