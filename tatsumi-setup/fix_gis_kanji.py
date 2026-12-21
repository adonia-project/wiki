import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

# Fix 1: I02 Okami-Tobu Airport (Terminal 2) — 貴船町 -> 岡見東部空港（第2ターミナル）
cursor.execute("UPDATE [00_OKAMI METRO STATIOND] SET name_jp = '岡見東部空港（第2ターミナル）' WHERE line_code = 'I' AND sequence = 2")
print("  I02: 貴船町 -> 岡見東部空港（第2ターミナル）")

# Fix 2: C20 City Hall (C) — 楽庵町 -> 市役所前
cursor.execute("UPDATE [00_OKAMI METRO STATIOND] SET name_jp = '市役所前' WHERE line_code = 'C' AND sequence = 20")
print("  C20: 楽庵町 -> 市役所前")

# Fix 3: D18 Shiba Park (D) — 暁町 -> 芝公園
cursor.execute("UPDATE [00_OKAMI METRO STATIOND] SET name_jp = '芝公園' WHERE line_code = 'D' AND sequence = 18")
print("  D18: 暁町 -> 芝公園")

# Fix 4: T52 Otori — 南鳳 -> 鳳
cursor.execute("UPDATE [00_OKAMI METRO STATIOND] SET name_jp = '鳳' WHERE line_code = 'T' AND sequence = 52")
print("  T52: 南鳳 -> 鳳")

conn.commit()

# Verify
print("\n=== VERIFICATION ===")
cursor.execute("SELECT line_code, sequence, name_en, name_jp FROM [00_OKAMI METRO STATIOND] WHERE (line_code='I' AND sequence=2) OR (line_code='C' AND sequence=20) OR (line_code='D' AND sequence=18) OR (line_code='T' AND sequence=52)")
for row in cursor.fetchall():
    print(f"  {row[0]} s{int(row[1]):02d}  {row[2]:45s}  {row[3]}")

conn.close()
print("\nGIS fixed!")
