import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
conn = sqlite3.connect(path)
cursor = conn.cursor()

# List all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
for row in cursor.fetchall():
    print(f"Table: {row[0]}")

# Check column names for each table
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
for table in tables:
    tname = table[0]
    cursor.execute(f"PRAGMA table_info('{tname}')")
    cols = [(r[1], r[2]) for r in cursor.fetchall()]
    print(f"\n  {tname} columns: {cols}")
    # Show first row
    cursor.execute(f"SELECT * FROM '{tname}' LIMIT 1")
    row = cursor.fetchone()
    if row:
        print(f"  First row: {row}")

conn.close()
