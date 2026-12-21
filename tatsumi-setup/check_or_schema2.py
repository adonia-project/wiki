import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

db_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'

conn = sqlite3.connect(db_path)
cur = conn.cursor()

# Check columns
cur.execute('PRAGMA table_info("OR Stations")')
cols = cur.fetchall()
print("OR Stations columns:")
for c in cols:
    print(f"  {c[1]} ({c[2]}) pk={c[5]}")

# Count rows
cur.execute('SELECT COUNT(*) FROM "OR Stations"')
print(f"\nRows: {cur.fetchone()[0]}")

# Sample row
cur.execute('SELECT * FROM "OR Stations" LIMIT 1')
sample = cur.fetchone()
if sample:
    print(f"\nSample row:")
    for i, c in enumerate(cols):
        val = sample[i]
        if isinstance(val, bytes):
            print(f"  {c[1]}: <{len(val)} bytes binary>")
        else:
            print(f"  {c[1]}: {val}")

# Show the Loop Line stations
print("\n\n=== OR Okami Loop Line stations ===")
cur.execute('SELECT fid, name_en, line_name, sequence, geom FROM "OR Stations" WHERE line_name = "OR Okami Loop Line" ORDER BY sequence')
for r in cur.fetchall():
    gtype = type(r[4]).__name__
    print(f"  fid={r[0]}  seq={r[3]}  name={r[1]}  line={r[2]}  geom_type={gtype}")

# Show the Main Line stations we need (for coordinates)
print("\n=== OR Main Line stations (for target coordinates) ===")
cur.execute('SELECT fid, name_en, sequence, geom FROM "OR Stations" WHERE line_name = "OR Main Line" AND name_en IN ("Hozumi-Oiwake", "Motomachi", "Kairyugawa", "Minami Isaniwa") ORDER BY sequence')
for r in cur.fetchall():
    print(f"  fid={r[0]}  seq={r[2]}  name={r[1]}")

conn.close()
