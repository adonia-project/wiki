import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
path = base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'

conn = sqlite3.connect(path)
cur = conn.cursor()

# Matsubara Oguni (匠座 → keep kanji, rename English)
cur.execute('UPDATE "Private Railways Stations" SET name_en = ? WHERE name_en = ? AND line_name = ?',
            ('Matsubara Oguni', 'Oguni', 'Matsubara Electric Railway Senri Line'))
print(f'Matsubara Oguni: {cur.rowcount}')

# Fukukyu Oyamada (安住浜 → keep kanji, rename English)
cur.execute('UPDATE "Private Railways Stations" SET name_en = ? WHERE name_en = ? AND line_name = ?',
            ('Fukukyu Oyamada', 'Oyamada', 'Fukukyu Fukushima Line'))
print(f'Fukukyu Oyamada: {cur.rowcount}')

conn.commit()
conn.close()
