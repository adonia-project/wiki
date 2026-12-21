import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

# List tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cursor.fetchall()]
print(f"Tables: {tables}")

# Find the line table
for t in tables:
    if 'Pkami' in t or 'Metro' in t or 'metro' in t:
        cursor.execute(f"PRAGMA table_info('{t}')")
        cols = [(r[1], r[2]) for r in cursor.fetchall()]
        print(f"\n{t} columns: {cols}")
        cursor.execute(f"SELECT * FROM '{t}' LIMIT 1")
        row = cursor.fetchone()
        print(f"  First row: {row}")

conn.close()
