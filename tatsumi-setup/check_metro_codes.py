import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
conn = sqlite3.connect(path)
cur = conn.cursor()

# Get line_code, station count, and first/last station names
cur.execute('''
    SELECT line_code, COUNT(*) as cnt,
           MIN(name_en) as first_name,
           MAX(name_en) as last_name
    FROM "00_OKAMI METRO STATIOND"
    GROUP BY line_code
    ORDER BY line_code
''')

print("=== Current Metro line_code values in GeoPackage ===")
print(f"{'Code':<6} {'Count':<8} {'Sample station':<40}")
print("-" * 60)
for code, cnt, first, last in cur.fetchall():
    print(f"{code:<6} {cnt:<8} {first} ... {last}")

# Also show first 5 stations per line for verification
print("\n=== First 5 stations per line ===")
cur.execute('SELECT DISTINCT line_code FROM "00_OKAMI METRO STATIOND" ORDER BY line_code')
codes = [r[0] for r in cur.fetchall()]
for code in codes:
    cur.execute('SELECT name_en, sequence FROM "00_OKAMI METRO STATIOND" WHERE line_code = ? ORDER BY sequence LIMIT 5', (code,))
    stations = cur.fetchall()
    print(f"\nLine {code}:")
    for name, seq in stations:
        print(f"  {seq:>3} {name}")

conn.close()
