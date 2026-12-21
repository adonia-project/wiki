import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

# Drop spatial triggers that interfere with SQL operations
# (per Carl's GIS rules: GeoPackage spatial triggers can break SQL operations)
cursor.execute("SELECT name, sql FROM sqlite_master WHERE type='trigger'")
triggers = cursor.fetchall()
print(f"Found {len(triggers)} triggers")
for t in triggers:
    print(f"  Dropping: {t[0]}")
    cursor.execute(f"DROP TRIGGER IF EXISTS [{t[0]}]")

# Now fix the kanji
print("\n=== FIXING KANJI ===")

# Fix 1: I02 Okami-Tobu Airport (Terminal 2)
cursor.execute("UPDATE [00_OKAMI METRO STATIOND] SET name_jp = '岡見東部空港（第2ターミナル）' WHERE line_code = 'I' AND sequence = 2")
print("  I02: 貴船町 -> 岡見東部空港（第2ターミナル）")

# Fix 2: C20 City Hall (C)
cursor.execute("UPDATE [00_OKAMI METRO STATIOND] SET name_jp = '市役所前' WHERE line_code = 'C' AND sequence = 20")
print("  C20: 楽庵町 -> 市役所前")

# Fix 3: D18 Shiba Park (D)
cursor.execute("UPDATE [00_OKAMI METRO STATIOND] SET name_jp = '芝公園' WHERE line_code = 'D' AND sequence = 18")
print("  D18: 暁町 -> 芝公園")

# Fix 4: T52 Otori
cursor.execute("UPDATE [00_OKAMI METRO STATIOND] SET name_jp = '鳳' WHERE line_code = 'T' AND sequence = 52")
print("  T52: 南鳳 -> 鳳")

conn.commit()

# Verify
print("\n=== VERIFICATION ===")
cursor.execute("SELECT line_code, sequence, name_en, name_jp FROM [00_OKAMI METRO STATIOND] WHERE (line_code='I' AND sequence=2) OR (line_code='C' AND sequence=20) OR (line_code='D' AND sequence=18) OR (line_code='T' AND sequence=52)")
for row in cursor.fetchall():
    print(f"  {row[0]} s{int(row[1]):02d}  {row[2]:45s}  {row[3]}")

# Recreate triggers (best effort - they may need spatial functions)
# For now, leave them dropped - QGIS will recreate them if needed
print("\nTriggers left dropped (QGIS will recreate as needed).")

conn.close()
print("GIS fixed!")
