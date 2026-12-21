import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5c.gpkg'

# Renames: (line_name, sequence) -> (new_name_en, new_name_jp)
renames = {
    ('OR Nishi-Harujima Main Line (Fukushima - Shinagawa)', 3.0): ('Hamadori', '浜通り'),
    ('OR Nishi-Harujima Main Line (Fukushima - Shinagawa)', 4.0): ('Omotego', '表郷'),
    ('OR Nishi-Harujima Main Line (Fukushima - Shinagawa)', 5.0): ('Naraha', '楢葉'),
    ('OR Nishi-Harujima Main Line (Fukushima - Shinagawa)', 6.0): ('Ogoe', '越江'),
    ('OR Nishi-Harujima Main Line (Fukushima - Shinagawa)', 7.0): ('Iitate', '飯舘'),
    ('OR Nishi-Harujima Main Line (Fukushima - Shinagawa)', 9.0): ('Adachi', '安達'),
    ('OR Nishi-Harujima Main Line (Fukushima - Shinagawa)', 11.0): ('Setoda', '瀬戸田'),
    ('OR Nishi-Harujima Main Line (Fukushima - Shinagawa)', 14.0): ('Wadomori', '和田森'),
    ('OR Nishi-Harujima Main Line (Fukushima - Shinagawa)', 18.0): ('Akune', '阿久根'),
    ('OR Nishi-Harujima Main Line (Fukushima - Shinagawa)', 21.0): ('Kikai', '喜界'),
    ('OR Fukushima Line', 27.0): ('Tokiwa', '常盤'),
}

conn = sqlite3.connect(path)
cur = conn.cursor()

# Drop triggers
cur.execute("SELECT name, sql FROM sqlite_master WHERE type='trigger' AND name LIKE 'rtree_%'")
rtree_triggers = cur.fetchall()
rtree_trigger_sqls = {}
for t_name, t_sql in rtree_triggers:
    rtree_trigger_sqls[t_name] = t_sql
    cur.execute(f'DROP TRIGGER IF EXISTS "{t_name}"')

for (line, seq), (new_en, new_jp) in renames.items():
    cur.execute(
        'UPDATE "OR Stations" SET name_en = ?, name_jp = ? WHERE line_name = ? AND sequence = ?',
        (new_en, new_jp, line, seq)
    )
    print(f"  seq={int(seq):>2}  {line:<45s} -> {new_en}")

# Recreate triggers
for t_name, t_sql in rtree_trigger_sqls.items():
    cur.execute(t_sql)

conn.commit()
conn.close()
print("\nDone.")
