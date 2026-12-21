import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Fix kanji for renamed stations
fixes = [
    # Tachikawa (was Wakabasaki) -> 立川, on OR Main and Toukai Main
    (base + r'\OR Railways\OR Stations v5c.gpkg', 'OR Stations', 'Tachikawa', '立川'),
    (base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', 'Private Railways Stations', 'Tachikawa', '立川'),
    # Akihara (was old Tachikawa on OR Main) -> 秋原
    (base + r'\OR Railways\OR Stations v5c.gpkg', 'OR Stations', 'Akihara', '秋原'),
    # Tsubakihara (was old Tachikawa on Toukai Main) -> 椿原
    (base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', 'Private Railways Stations', 'Tsubakihara', '椿原'),
    # Oguni on Private Matsubara -> this is a different station, needs matching kanji
    # Check what the English name is now (may have been prefixed)
]

# Also check Oguni and Oyamada on Private — they may have been company-prefixed
conn = sqlite3.connect(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')
cur = conn.cursor()
cur.execute('SELECT name_en, name_jp, line_name FROM "Private Railways Stations" WHERE name_en LIKE ? OR name_en LIKE ?', ('%Oguni%','%Oyamada%'))
priv_oguni_oyamada = cur.fetchall()
conn.close()

print("Private Oguni/Oyamada stations:")
for name, jp, line in priv_oguni_oyamada:
    print(f"  {name:30s} | {jp or 'None':10s} | {line}")

# Apply fixes
applied = 0
for path, table, name_en, kanji in fixes:
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute(f'UPDATE "{table}" SET name_jp = ? WHERE name_en = ?', (kanji, name_en))
    applied += cur.rowcount
    conn.commit()
    conn.close()

print(f"\nKanji fixes applied: {applied}")

# Now check Oguni and Oyamada on Private
# If they were company-prefixed, the kanji might be for a different name
for name, jp, line in priv_oguni_oyamada:
    if 'Matsubara' in line and 'Oguni' in name:
        # This is Matsubara Oguni — different station, kanji 匠座 doesn't match
        # Need a kanji that reads as Oguni (or the prefixed name)
        if name == 'Matsubara Oguni':
            # Keep 匠座 but... it doesn't read as Oguni
            # Actually this is a different station — the kanji might be intentional
            print(f"\n  Matsubara Oguni: kanji {jp} — this is a different station, kanji may be intentional")
        elif name == 'Oguni':
            print(f"\n  Oguni on {line}: kanji {jp} — still using original name")
    if 'Fukukyu' in line and 'Oyamada' in name:
        if name == 'Fukukyu Oyamada':
            print(f"\n  Fukukyu Oyamada: kanji {jp} — different station, kanji may be intentional")
        elif name == 'Oyamada':
            print(f"\n  Oyamada on {line}: kanji {jp} — still using original name")
