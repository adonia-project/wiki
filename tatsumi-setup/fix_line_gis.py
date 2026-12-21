import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

# Drop spatial triggers first
cursor.execute("SELECT name FROM sqlite_master WHERE type='trigger'")
triggers = cursor.fetchall()
for t in triggers:
    cursor.execute(f"DROP TRIGGER IF EXISTS [{t[0]}]")
print(f"Dropped {len(triggers)} triggers")

# Fix 1: Imaichi Line voltage: 750 V DC -> 1500 V DC
cursor.execute("UPDATE [Pkami Metro] SET voltage = '1500 V DC' WHERE [letter code] = 'I'")
print("  I: voltage 750 V DC -> 1500 V DC")

# Fix 2: Chuo Line name: Chuo -> Chūō
cursor.execute("UPDATE [Pkami Metro] SET Name = 'Chūō Line' WHERE [letter code] = 'C'")
print("  C: Name 'Chuo Line' -> 'Chūō Line'")

conn.commit()

# Verify
print("\n=== VERIFICATION ===")
cursor.execute("SELECT [letter code], Name, voltage FROM [Pkami Metro] ORDER BY [letter code]")
for row in cursor.fetchall():
    print(f"  {row[0]}  {row[1]:25s}  {row[2]}")

conn.close()
print("\nGIS fixed!")
