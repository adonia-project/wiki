import sqlite3, sys, math, struct
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

or_path = f'{base}\\OR Railways\\OR Stations v5c.gpkg'
metro_path = f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO STATIOND.gpkg'
priv_path = f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'

def parse_geom(blob):
    if blob[:2] != b'GP': return None
    wkb = blob[8:]
    if len(wkb) < 21: return None
    bo = wkb[0]; fmt = '<' if bo == 1 else '>'
    gt = struct.unpack(fmt + 'I', wkb[1:5])[0]
    if gt != 1: return None
    lon = struct.unpack(fmt + 'd', wkb[5:13])[0]
    lat = struct.unpack(fmt + 'd', wkb[13:21])[0]
    return (lat, lon)

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1); dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return R * 2 * math.asin(math.sqrt(a))

# ============================================================
# Step 1: Revert wrong renames
# ============================================================
reverts = [
    # OR Fukushima -> Fukushima (revert)
    (or_path, 'OR Stations', 'OR Fukushima', 'Fukushima'),
    # Fukukyu Fukushima -> Fukushima (revert)
    (priv_path, 'Private Railways Stations', 'Fukukyu Fukushima', 'Fukushima'),
    # OR Yonezawa -> Yonezawa (revert)
    (or_path, 'OR Stations', 'OR Yonezawa', 'Yonezawa'),
    # Yometsu Yonezawa -> Yonezawa (revert)
    (priv_path, 'Private Railways Stations', 'Yometsu Yonezawa', 'Yonezawa'),
    # OR Samegawa -> Samegawa (revert)
    (or_path, 'OR Stations', 'OR Samegawa', 'Samegawa'),
    # OR Misaki -> Misaki (revert)
    (or_path, 'OR Stations', 'OR Misaki', 'Misaki'),
    # Okaden Misaki -> Misaki (revert)
    (priv_path, 'Private Railways Stations', 'Okaden Misaki', 'Misaki'),
    # OR Nishio -> Nishio (revert)
    (or_path, 'OR Stations', 'OR Nishio', 'Nishio'),
    # Akitetsu Nishio -> Nishio (revert)
    (priv_path, 'Private Railways Stations', 'Akitetsu Nishio', 'Nishio'),
]

# Also revert other wrongly prefixed ones where the OR station IS the city
# These were renamed but should be reverted because OR is the main station
reverts += [
    # OR Habu -> Habu (OR is the city station, Yometsu is the separate one)
    (or_path, 'OR Stations', 'OR Habu', 'Habu'),
    # OR Hikari -> Hikari (OR Main is the city, Metro N is separate)
    (or_path, 'OR Stations', 'OR Hikari', 'Hikari'),
    # OR Hojo -> Hojo (OR is the main, Metro H is separate)
    (or_path, 'OR Stations', 'OR Hojo', 'Hojo'),
    # OR Iwaida -> Iwaida (OR Iyo is separate, Metro/Matsubara are together)
    (or_path, 'OR Stations', 'OR Iwaida', 'Iwaida'),
    # OR Kaidocho -> Kaidocho (OR is main, Metro S is separate)
    (or_path, 'OR Stations', 'OR Kaidocho', 'Kaidocho'),
    # OR Karakocho -> Karakocho (OR is main, Metro H is separate)
    (or_path, 'OR Stations', 'OR Karakocho', 'Karakocho'),
    # OR Masaki -> Masaki (OR Main is main, Metro M is separate)
    (or_path, 'OR Stations', 'OR Masaki', 'Masaki'),
    # OR Misake -> Misake (OR is main, Metro M is separate)
    (or_path, 'OR Stations', 'OR Misake', 'Misake'),
    # OR Mitsuminato -> Mitsuminato (OR/Metro together, Sanshi is separate)
    (or_path, 'OR Stations', 'OR Mitsuminato', 'Mitsuminato'),
    # OR Mugishima -> Mugishima (OR Loop is main, Metro M is separate)
    (or_path, 'OR Stations', 'OR Mugishima', 'Mugishima'),
    # OR Nishi-Kamiya -> Nishi-Kamiya (OR is main, Metro M is separate)
    (or_path, 'OR Stations', 'OR Nishi-Kamiya', 'Nishi-Kamiya'),
    # OR Satomura -> Satomura (OR is main, Metro T is separate)
    (or_path, 'OR Stations', 'OR Satomura', 'Satomura'),
    # OR Shigenobu -> Shigenobu (OR is main, Metro N is separate)
    (or_path, 'OR Stations', 'OR Shigenobu', 'Shigenobu'),
    # OR Suzurancho -> Suzurancho (OR is main, Metro N is separate)
    (or_path, 'OR Stations', 'OR Suzurancho', 'Suzurancho'),
    # OR Takahama -> Takahama (Metro/OR Iwashi together, Tokuden is separate)
    (or_path, 'OR Stations', 'OR Takahama', 'Takahama'),
    # OR Takanoko -> Takanoko (OR/Metro together, Yometsu is separate)
    (or_path, 'OR Stations', 'OR Takanoko', 'Takanoko'),
    # OR Tatara -> Tatara (OR is main, Metro M is separate)
    (or_path, 'OR Stations', 'OR Tatara', 'Tatara'),
    # OR Tokuyama -> Tokuyama (OR is main, Tokuden is separate)
    (or_path, 'OR Stations', 'OR Tokuyama', 'Tokuyama'),
]

# Apply reverts
reverted = 0
for path, table, old, new in reverts:
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute(f'UPDATE "{table}" SET name_en = ? WHERE name_en = ?', (new, old))
    reverted += cur.rowcount
    conn.commit()
    conn.close()

print(f"Reverted: {reverted}")

# ============================================================
# Step 2: Apply correct renames
# ============================================================
# New names for the stations that should be renamed

# Metro D "Fukushima" (76 km from OR Fukushima city) -> new name
# Metro C "Yonezawa" (35 km from OR Yonezawa city) -> new name
# Samegawa: rename Nishi-Harujima one (寒川, cold river) -> Samukawa
# Misaki: all 3 get new names
# Nishio: keep OR Okazaki, rename the other 2

# First, find the fids for the stations to rename
def find_station(path, table, name_en, line_name=None, lat_range=None):
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    if line_name:
        cur.execute(f'SELECT fid, name_en, line_name, geom FROM "{table}" WHERE name_en = ? AND line_name = ?', (name_en, line_name))
    else:
        cur.execute(f'SELECT fid, name_en, line_name, geom FROM "{table}" WHERE name_en = ?', (name_en,))
    results = []
    for fid, ne, ln, geom in cur.fetchall():
        c = parse_geom(geom) if geom else None
        results.append((fid, ne, ln, c))
    conn.close()
    return results

applied = []

# 1. Metro D "Fukushima" -> Kurosaki (黒崎)
conn = sqlite3.connect(metro_path)
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'gpkg_%' AND name NOT LIKE 'rtree_%' AND name NOT LIKE 'sqlite_%'")
mt = cur.fetchone()[0]
# Find Metro D Fukushima
cur.execute(f'SELECT fid, name_en, line_code, geom FROM "{mt}" WHERE name_en = ?', ('Fukushima',))
for fid, ne, lc, geom in cur.fetchall():
    c = parse_geom(geom) if geom else None
    if c and lc == 'D':
        cur.execute(f'UPDATE "{mt}" SET name_en = ?, name_jp = ? WHERE fid = ?', ('Kurosaki', '黒崎', fid))
        applied.append(('Fukushima', 'Kurosaki', 'Metro D', f'{c[0]:.4f}, {c[1]:.4f}'))
conn.commit()
conn.close()

# 2. Metro C "Yonezawa" -> Kawahara (川原)
conn = sqlite3.connect(metro_path)
cur = conn.cursor()
cur.execute(f'SELECT fid, name_en, line_code, geom FROM "{mt}" WHERE name_en = ?', ('Yonezawa',))
for fid, ne, lc, geom in cur.fetchall():
    c = parse_geom(geom) if geom else None
    if c and lc == 'C':
        cur.execute(f'UPDATE "{mt}" SET name_en = ?, name_jp = ? WHERE fid = ?', ('Kawahara', '川原', fid))
        applied.append(('Yonezawa', 'Kawahara', 'Metro C', f'{c[0]:.4f}, {c[1]:.4f}'))
conn.commit()
conn.close()

# 3. Samegawa: rename Nishi-Harujima one (寒川) -> Samukawa (寒川 read differently)
conn = sqlite3.connect(or_path)
cur = conn.cursor()
cur.execute('SELECT fid, name_en, line_name, name_jp, geom FROM "OR Stations" WHERE name_en = ?', ('Samegawa',))
for fid, ne, ln, jp, geom in cur.fetchall():
    c = parse_geom(geom) if geom else None
    if ln == 'OR Nishi-Harujima Main Line':
        cur.execute('UPDATE "OR Stations" SET name_en = ? WHERE fid = ?', ('Samukawa', fid))
        applied.append(('Samegawa', 'Samukawa', ln, f'{c[0]:.4f}, {c[1]:.4f}' if c else ''))
conn.commit()
conn.close()

# 4. Misaki: all 3 get new names
# OR Iwashi Misaki -> Akihama (秋浜)
# OR Nishi-Harujima Misaki -> Tsubakiyama (椿山)
# Okaden Misaki -> Nagisahara (渚原)
conn = sqlite3.connect(or_path)
cur = conn.cursor()
cur.execute('SELECT fid, name_en, line_name, geom FROM "OR Stations" WHERE name_en = ?', ('Misaki',))
for fid, ne, ln, geom in cur.fetchall():
    c = parse_geom(geom) if geom else None
    if ln == 'OR Iwashi Line':
        cur.execute('UPDATE "OR Stations" SET name_en = ?, name_jp = ? WHERE fid = ?', ('Akihama', '秋浜', fid))
        applied.append(('Misaki', 'Akihama', ln, f'{c[0]:.4f}, {c[1]:.4f}' if c else ''))
    elif ln == 'OR Nishi-Harujima Main Line':
        cur.execute('UPDATE "OR Stations" SET name_en = ?, name_jp = ? WHERE fid = ?', ('Tsubakiyama', '椿山', fid))
        applied.append(('Misaki', 'Tsubakiyama', ln, f'{c[0]:.4f}, {c[1]:.4f}' if c else ''))
conn.commit()
conn.close()

conn = sqlite3.connect(priv_path)
cur = conn.cursor()
cur.execute('SELECT fid, name_en, line_name, geom FROM "Private Railways Stations" WHERE name_en = ?', ('Misaki',))
for fid, ne, ln, geom in cur.fetchall():
    c = parse_geom(geom) if geom else None
    if 'Okaden' in ln:
        cur.execute('UPDATE "Private Railways Stations" SET name_en = ?, name_jp = ? WHERE fid = ?', ('Nagisahara', '渚原', fid))
        applied.append(('Misaki', 'Nagisahara', ln, f'{c[0]:.4f}, {c[1]:.4f}' if c else ''))
conn.commit()
conn.close()

# 5. Nishio: keep OR Okazaki, rename the other 2
# OR Nishi-Harujima Nishio -> Minaminishio (南西尾)
# Akitetsu Naraha Nishio -> Nishiura (西浦)
conn = sqlite3.connect(or_path)
cur = conn.cursor()
cur.execute('SELECT fid, name_en, line_name, geom FROM "OR Stations" WHERE name_en = ?', ('Nishio',))
for fid, ne, ln, geom in cur.fetchall():
    c = parse_geom(geom) if geom else None
    if ln == 'OR Nishi-Harujima Main Line':
        cur.execute('UPDATE "OR Stations" SET name_en = ?, name_jp = ? WHERE fid = ?', ('Minaminishio', '南西尾', fid))
        applied.append(('Nishio', 'Minaminishio', ln, f'{c[0]:.4f}, {c[1]:.4f}' if c else ''))
conn.commit()
conn.close()

conn = sqlite3.connect(priv_path)
cur = conn.cursor()
cur.execute('SELECT fid, name_en, line_name, geom FROM "Private Railways Stations" WHERE name_en = ?', ('Nishio',))
for fid, ne, ln, geom in cur.fetchall():
    c = parse_geom(geom) if geom else None
    if 'Akitetsu' in ln:
        cur.execute('UPDATE "Private Railways Stations" SET name_en = ?, name_jp = ? WHERE fid = ?', ('Nishiura', '西浦', fid))
        applied.append(('Nishio', 'Nishiura', ln, f'{c[0]:.4f}, {c[1]:.4f}' if c else ''))
conn.commit()
conn.close()

# ============================================================
# Print results
# ============================================================
print(f"\n{'='*60}")
print(f"REVERTED: {reverted} stations back to original names")
print(f"{'='*60}")

print(f"\n{'='*60}")
print(f"NEW RENAMES APPLIED: {len(applied)}")
print(f"{'='*60}")
for old, new, line, coords in applied:
    print(f"  {old:15s} -> {new:15s} | {line} | {coords}")
