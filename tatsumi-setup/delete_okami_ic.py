import sys
sys.stdout.reconfigure(encoding='utf-8')
"""Remove Okami IC (CAP_OK01) features from the junction tables, trigger-safe."""
import sqlite3

HW = r'C:/Users/Carl/OneDrive/Pictures/02_CITY JOURNAL ARCHIVES/00_OKAIKEN MAIN ARCHIVES/04_MAPS/Highways of Okaiken.gpkg'
con = sqlite3.connect(HW)
cur = con.cursor()

tables = ['junction_elements', 'junction_decks', 'junction_nodes', 'junction_footprints']
triggers = {}
for t in tables:
    cur.execute("SELECT name, sql FROM sqlite_master WHERE type='trigger' AND tbl_name=?", (t,))
    triggers[t] = cur.fetchall()
    for name, _ in triggers[t]:
        cur.execute(f"DROP TRIGGER IF EXISTS \"{name}\"")

for t in tables:
    if t == 'junction_elements':
        cur.execute("DELETE FROM junction_elements WHERE jct_node_id='CAP_OK01' AND elem_id NOT LIKE 'IC01_ML%'")
    else:
        cur.execute(f"DELETE FROM {t} WHERE jct_node_id='CAP_OK01'")
    print(t, 'deleted', cur.rowcount)
    # purge rtree index entries
    rt = f"rtree_{t}_geom"
    try:
        cur.execute(f"DELETE FROM {rt} WHERE id NOT IN (SELECT fid FROM {t})")
        print(' ', rt, 'purged')
    except Exception as e:
        print(' ', rt, 'skip:', e)

for t, trigs in triggers.items():
    for name, sql in trigs:
        cur.execute(sql)
        print('recreated trigger', name)

con.commit()
cur.execute("SELECT COUNT(*) FROM junction_elements WHERE jct_node_id='CAP_OK01'")
print('remaining elements:', cur.fetchone()[0])
con.close()
