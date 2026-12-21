# -*- coding: utf-8 -*-
"""Surgical GPKG rename via SQLite, working around R*Tree triggers (which need GDAL's
ST_IsEmpty). Save trigger SQL -> drop -> update -> recreate verbatim."""
import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

P = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Highways of Okaiken.gpkg'
TABLES = ('expressway_segments', 'expressway_nodes')

con = sqlite3.connect(P)
cur = con.cursor()

# 1. Save all triggers on the two tables
triggers = cur.execute(
    "SELECT name, sql FROM sqlite_master WHERE type='trigger' AND tbl_name IN (?, ?)",
    TABLES).fetchall()
print('triggers found:', [t[0] for t in triggers])

# 2. Drop them
for name, _ in triggers:
    cur.execute(f'DROP TRIGGER IF EXISTS "{name}"')

# 3. Apply ordered replacements (longest first)
REN = [
    ('Seto-Suzuka West Portal Tunnel', 'Sanzu-Kochi Link Tunnel'),
    ('Great Seto-Suzuka Bridge', 'Sanzu-Kochi Link Bridge'),
    ('Seto-Suzuka West Portal Bridge', 'Sanzu-Kochi West Portal Bridge'),
    ('Seto-Suzuka West Portal', 'Sanzu-Kochi West Portal'),
    ('Seto-Suzuka East Portal', 'Sanzu-Kochi East Portal'),
]
total = 0
for t in TABLES:
    cols = [r[1] for r in cur.execute(f'PRAGMA table_info("{t}")').fetchall()]
    for c in cols:
        n = cur.execute(f'SELECT COUNT(*) FROM "{t}" WHERE "{c}" LIKE \'%Seto-Suzuka%\'').fetchone()[0]
        if not n:
            continue
        for old, new in REN:
            cur.execute(f'UPDATE "{t}" SET "{c}" = REPLACE("{c}", ?, ?) WHERE "{c}" LIKE ?',
                        (old, new, '%' + old + '%'))
            if cur.rowcount:
                print(f'  {t}.{c}: {cur.rowcount} rows: {old} -> {new}')
                total += cur.rowcount

# 4. Recreate triggers verbatim
for name, sql in triggers:
    cur.execute(sql)
con.commit()

# 5. Verify
left = 0
for t in TABLES:
    cols = [r[1] for r in cur.execute(f'PRAGMA table_info("{t}")').fetchall()]
    for c in cols:
        left += cur.execute(f'SELECT COUNT(*) FROM "{t}" WHERE "{c}" LIKE \'%Seto-Suzuka%\'').fetchone()[0]
n_tr = cur.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='trigger' AND tbl_name IN (?, ?)", TABLES).fetchone()[0]
print(f'rows updated: {total} | remaining Seto-Suzuka cells: {left} | triggers restored: {n_tr}/{len(triggers)}')
con.close()
print('done')
