import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5c.gpkg'
conn = sqlite3.connect(path)
cur = conn.cursor()

cur.execute('SELECT fid, name_en, line_name, sequence, municipality, prefecture, prefecture_iso FROM "OR Stations" WHERE name_en = "Shinagawa"')
print("Shinagawa stations in DB:")
for r in cur.fetchall():
    print(f"  {r}")

cur.execute('SELECT fid, name_en, line_name, sequence, municipality, prefecture, prefecture_iso FROM "OR Stations" WHERE name_en = "Nihonmatsu"')
print("\nNihonmatsu stations in DB:")
for r in cur.fetchall():
    print(f"  {r}")

conn.close()
