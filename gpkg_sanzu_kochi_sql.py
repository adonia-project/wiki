# -*- coding: utf-8 -*-
"""Surgical GPKG rename via SQLite: Seto-Suzuka -> Sanzu-Kochi on the O-1's structures.
Only text cells are touched; geometries, layers, and metadata untouched."""
import sqlite3, sys, os
sys.stdout.reconfigure(encoding='utf-8')

P = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Highways of Okaiken.gpkg'
TMP = P + '.tmp_rename'
if os.path.exists(TMP):
    os.remove(TMP)
    print('removed stale tmp_rename')

con = sqlite3.connect(P)
cur = con.cursor()

# 1. Survey: which tables/columns contain 'Seto-Suzuka'?
tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
print('tables:', tables)
hits = []
for t in tables:
    cols = [r[1] for r in cur.execute(f'PRAGMA table_info("{t}")').fetchall()]
    for c in cols:
        try:
            n = cur.execute(f'SELECT COUNT(*) FROM "{t}" WHERE "{c}" LIKE \'%Seto-Suzuka%\'').fetchone()[0]
        except Exception:
            continue
        if n:
            hits.append((t, c, n))
for t, c, n in hits:
    print(f'  {t}.{c}: {n} rows')

# 2. Apply ordered replacements (longest first)
REN = [
    ('Seto-Suzuka West Portal Tunnel', 'Sanzu-Kochi Link Tunnel'),
    ('Great Seto-Suzuka Bridge', 'Sanzu-Kochi Link Bridge'),
    ('Seto-Suzuka West Portal Bridge', 'Sanzu-Kochi West Portal Bridge'),
    ('Seto-Suzuka West Portal', 'Sanzu-Kochi West Portal'),
    ('Seto-Suzuka East Portal', 'Sanzu-Kochi East Portal'),
]
for t, c, n in hits:
    for old, new in REN:
        cur.execute(f'UPDATE "{t}" SET "{c}" = REPLACE("{c}", ?, ?) WHERE "{c}" LIKE ?', (old, new, '%' + old + '%'))
        if cur.rowcount:
            print(f'  {t}.{c}: {cur.rowcount} rows: {old} -> {new}')

con.commit()
# verify
left = 0
for t, c, n in hits:
    left += cur.execute(f'SELECT COUNT(*) FROM "{t}" WHERE "{c}" LIKE \'%Seto-Suzuka%\'').fetchone()[0]
print('remaining Seto-Suzuka cells:', left)
con.close()
print('done')
