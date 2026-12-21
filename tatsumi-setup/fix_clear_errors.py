import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Fix 3 clear kanji errors
# 1. Beni → 柊町 → should be 紅 (beni = crimson)
# 2. Mokkoumachi → 榔 → should be 榔町 (add missing 町)
# 3. Kawanakajima → 川町 → should be 川中島 (Kawanakajima)

metro_path = base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'

conn = sqlite3.connect(metro_path)
cur = conn.cursor()

# Get table name
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'gpkg_%' AND name NOT LIKE 'rtree_%' AND name NOT LIKE 'sqlite_%'")
mt = cur.fetchone()[0]

# 1. Beni → 紅
cur.execute(f'UPDATE "{mt}" SET name_jp = ? WHERE name_en = ?', ('紅', 'Beni'))
print(f'1. Beni → 紅: {cur.rowcount} rows')

# 2. Mokkoumachi → 榔町
cur.execute(f'UPDATE "{mt}" SET name_jp = ? WHERE name_en = ?', ('榔町', 'Mokkoumachi (H)'))
print(f'2. Mokkoumachi → 榔町: {cur.rowcount} rows')

# 3. Kawanakajima → 川中島
cur.execute(f'UPDATE "{mt}" SET name_jp = ? WHERE name_en = ?', ('川中島', 'Kawanakajima'))
print(f'3. Kawanakajima → 川中島: {cur.rowcount} rows')

conn.commit()
conn.close()
