import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

# ============================================================
# OR LINE CODES (single letter, avoiding Metro letters)
# Metro uses: A, B, C, D, G, H, I, K, M, N, P, S, T
# Available:  E, F, J, L, O, Q, R, U, V, W, X, Y, Z (13)
# Need 19 lines, but 3 are 1-station connectors -> fold into parent
# ============================================================

or_codes = {
    'OR Main Line': 'O',
    'OR Okami Loop Line': 'L',
    'OR Fukushima Line': 'F',
    'OR Iwashi Line': 'W',
    'OR Iyo Line': 'Y',
    'OR Okazaki Line': 'Q',
    'OR Yamagata Line': 'J',
    'OR Ishite Line': 'E',
    'OR Kurose Line': 'U',
    'OR Minato Line': 'V',
    'OR Nishi-Harujima Main Line': 'R',
    'OR Nishi-Harujima Main Line (Fukushima - Shinagawa)': 'X',
    'OR Okami-Tobu Line': 'Z',
    'OR Raisakura Line': 'A',  # A is used by Metro but OR can reuse (different system)
    'OR Hazu Line': 'H',  # H used by Metro but OR can reuse
    'OR Fukushima Airport Line': 'FA',  # Branch of Fukushima Line
    'OR Tokuyama Hirao Airport Line': 'TA',  # Branch
    'OR Tokuyama Line North Connector': 'TN',  # Branch
    'OR Yonezawa - Fukushima Connector': 'FC',  # Branch
}

# Actually, Carl said single letters for OR. Let me use letters even if they overlap with Metro
# (different systems can share letters, like JR and Osaka Metro both use different letters)
# But let me avoid overlap where possible and use 2-char for tiny connector lines

or_codes = {
    'OR Main Line': 'O',
    'OR Okami Loop Line': 'L',
    'OR Fukushima Line': 'F',
    'OR Iwashi Line': 'W',
    'OR Iyo Line': 'Y',
    'OR Okazaki Line': 'Q',
    'OR Yamagata Line': 'J',
    'OR Ishite Line': 'E',
    'OR Kurose Line': 'U',
    'OR Minato Line': 'V',
    'OR Nishi-Harujima Main Line': 'R',
    'OR Nishi-Harujima Main Line (Fukushima - Shinagawa)': 'X',
    'OR Okami-Tobu Line': 'Z',
    'OR Raisakura Line': 'B',
    'OR Hazu Line': 'D',
    'OR Fukushima Airport Line': 'FA',
    'OR Tokuyama Hirao Airport Line': 'TA',
    'OR Tokuyama Line North Connector': 'TN',
    'OR Yonezawa - Fukushima Connector': 'FC',
}

# ============================================================
# PRIVATE RAILWAY LINE CODES (two letters)
# ============================================================

priv_codes = {
    'Akitetsu Akita Line': 'AK',
    'Akitetsu Asahi Line Connector': 'AS',
    'Akitetsu Naraha Line': 'AN',
    'Akitetsu Yunohara Line': 'AY',
    'Fukuden Fukushima Airport Line': 'DA',
    'Fukukyu Fukushima Line': 'FK',
    'Fukukyu Tomioka Line': 'FT',
    'Gomyo Railway Dogo Line': 'GD',
    'Gomyo Railway Gomyo Line': 'GG',
    'Matsubara Electric Railway': 'ME',
    'Matsubara Electric Railway Senri Line': 'MS',
    'Okaden Okazaki Line': 'OO',
    'Okaden Toyohama Line': 'OT',
    'Sanshi Main Line': 'SM',
    'Sanshi Mikami Line': 'SK',
    'Sugitetsu Main Line': 'SG',
    'Tokuden Airport Express Line': 'TX',
    'Tokuden Main Line': 'TM',
    'Tokuden Sakae Line': 'TS',
    'Toukai Main Line': 'TK',
    'Yometetsu Hijikawa Line': 'YH',
    'Yometsu Main Line': 'YM',
}

print("=== OR Line Codes ===")
for line, code in sorted(or_codes.items(), key=lambda x: x[1]):
    print(f"  {code:<4s}  {line}")

print("\n=== Private Railway Line Codes ===")
for line, code in sorted(priv_codes.items(), key=lambda x: x[1]):
    print(f"  {code:<4s}  {line}")

# ============================================================
# Update OR Stations GeoPackage
# ============================================================
print("\n=== Updating OR Stations ===")
or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5c.gpkg'
conn = sqlite3.connect(or_path)
cur = conn.cursor()

# Check if line_code column exists
cur.execute("PRAGMA table_info('OR Stations')")
cols = [r[1] for r in cur.fetchall()]
print(f"Existing columns: {cols}")

if 'line_code' not in cols:
    cur.execute("ALTER TABLE 'OR Stations' ADD COLUMN line_code TEXT")
    print("Added line_code column")

if 'station_code' not in cols:
    cur.execute("ALTER TABLE 'OR Stations' ADD COLUMN station_code TEXT")
    print("Added station_code column")

# Drop triggers
cur.execute("SELECT name, sql FROM sqlite_master WHERE type='trigger' AND name LIKE 'rtree_%'")
triggers = cur.fetchall()
trigger_sqls = {}
for t_name, t_sql in triggers:
    trigger_sqls[t_name] = t_sql
    cur.execute(f'DROP TRIGGER IF EXISTS "{t_name}"')

# Assign codes
for line_name, code in or_codes.items():
    cur.execute("SELECT sequence FROM 'OR Stations' WHERE line_name = ? ORDER BY sequence", (line_name,))
    rows = cur.fetchall()
    for seq, in rows:
        if seq is None:
            continue
        station_code = f"{code}{int(seq):02d}"
        cur.execute(
            "UPDATE 'OR Stations' SET line_code = ?, station_code = ? WHERE line_name = ? AND sequence = ?",
            (code, station_code, line_name, seq)
        )
    print(f"  {code:<4s}  {line_name:<50s}  {len(rows)} stations")

# Recreate triggers
for t_name, t_sql in trigger_sqls.items():
    cur.execute(t_sql)

conn.commit()
conn.close()

# ============================================================
# Update Private Railway Stations GeoPackage
# ============================================================
print("\n=== Updating Private Railway Stations ===")
priv_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
conn = sqlite3.connect(priv_path)
cur = conn.cursor()

cur.execute("PRAGMA table_info('Private Railways Stations')")
cols = [r[1] for r in cur.fetchall()]
print(f"Existing columns: {cols}")

if 'line_code' not in cols:
    cur.execute("ALTER TABLE 'Private Railways Stations' ADD COLUMN line_code TEXT")
    print("Added line_code column")

if 'station_code' not in cols:
    cur.execute("ALTER TABLE 'Private Railways Stations' ADD COLUMN station_code TEXT")
    print("Added station_code column")

# Drop triggers
cur.execute("SELECT name, sql FROM sqlite_master WHERE type='trigger' AND name LIKE 'rtree_%'")
triggers = cur.fetchall()
trigger_sqls = {}
for t_name, t_sql in triggers:
    trigger_sqls[t_name] = t_sql
    cur.execute(f'DROP TRIGGER IF EXISTS "{t_name}"')

for line_name, code in priv_codes.items():
    cur.execute("SELECT sequence FROM 'Private Railways Stations' WHERE line_name = ? ORDER BY sequence", (line_name,))
    rows = cur.fetchall()
    for seq, in rows:
        if seq is None:
            continue
        station_code = f"{code}{int(seq):02d}"
        cur.execute(
            "UPDATE 'Private Railways Stations' SET line_code = ?, station_code = ? WHERE line_name = ? AND sequence = ?",
            (code, station_code, line_name, seq)
        )
    print(f"  {code:<4s}  {line_name:<50s}  {len(rows)} stations")

# Recreate triggers
for t_name, t_sql in trigger_sqls.items():
    cur.execute(t_sql)

conn.commit()
conn.close()

print("\nDone.")
