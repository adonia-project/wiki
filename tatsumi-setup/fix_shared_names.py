import sqlite3, sys, math, struct
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return R * 2 * math.asin(math.sqrt(a))

def parse_geom(blob):
    if blob[:2] != b'GP': return None
    wkb = blob[8:]
    if len(wkb) < 21: return None
    bo = wkb[0]
    fmt = '<' if bo == 1 else '>'
    gt = struct.unpack(fmt + 'I', wkb[1:5])[0]
    if gt != 1: return None
    lon = struct.unpack(fmt + 'd', wkb[5:13])[0]
    lat = struct.unpack(fmt + 'd', wkb[13:21])[0]
    return (lat, lon)

def get_company(line_name):
    if 'Tokuden' in line_name: return 'Tokuden'
    if 'Toukai' in line_name: return 'Toukai'
    if 'Okaden' in line_name: return 'Okaden'
    if 'Akitetsu' in line_name: return 'Akitetsu'
    if 'Fukukyu' in line_name: return 'Fukukyu'
    if 'Fukuden' in line_name: return 'Fukuden'
    if 'Yometsu' in line_name: return 'Yometsu'
    if 'Yometetsu' in line_name: return 'Yometetsu'
    if 'Sanshi' in line_name: return 'Sanshi'
    if 'Matsubara' in line_name: return 'Matsubara'
    if 'Sugitetsu' in line_name: return 'Sugitetsu'
    if 'Gomyo' in line_name: return 'Gomyo'
    return None

def sys_priority(system):
    if system == 'Metro': return 3
    if system == 'OR': return 2
    return 1

# Load all stations
all_stations = []
or_path = f'{base}\\OR Railways\\OR Stations v5c.gpkg'
metro_path = f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO STATIOND.gpkg'
priv_path = f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'

conn = sqlite3.connect(or_path)
cur = conn.cursor()
cur.execute('SELECT fid, name_en, line_name, geom FROM "OR Stations"')
for fid, name_en, line_name, geom in cur.fetchall():
    c = parse_geom(geom) if geom else None
    if c: all_stations.append({'name':name_en,'sys':'OR','line':line_name,'lat':c[0],'lon':c[1],'fid':fid,'path':or_path,'table':'OR Stations'})
conn.close()

conn = sqlite3.connect(metro_path)
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'gpkg_%' AND name NOT LIKE 'rtree_%' AND name NOT LIKE 'sqlite_%'")
mt = cur.fetchone()[0]
cur.execute(f'SELECT fid, name_en, line_code, geom FROM "{mt}"')
for fid, name_en, line_code, geom in cur.fetchall():
    c = parse_geom(geom) if geom else None
    if c: all_stations.append({'name':name_en,'sys':'Metro','line':f'Line {line_code}','lat':c[0],'lon':c[1],'fid':fid,'path':metro_path,'table':mt})
conn.close()

conn = sqlite3.connect(priv_path)
cur = conn.cursor()
cur.execute('SELECT fid, name_en, line_name, geom FROM "Private Railways Stations"')
for fid, name_en, line_name, geom in cur.fetchall():
    c = parse_geom(geom) if geom else None
    if c: all_stations.append({'name':name_en,'sys':'Private','line':line_name,'lat':c[0],'lon':c[1],'fid':fid,'path':priv_path,'table':'Private Railways Stations'})
conn.close()

# Group by name
groups = defaultdict(list)
for s in all_stations:
    groups[s['name']].append(s)

# Find separated names (>=0.5 km)
separated = {}
for name, locs in groups.items():
    if len(locs) < 2: continue
    max_d = 0
    for i in range(len(locs)):
        for j in range(i+1, len(locs)):
            d = haversine(locs[i]['lat'], locs[i]['lon'], locs[j]['lat'], locs[j]['lon'])
            if d > max_d: max_d = d
    if max_d >= 0.5:
        separated[name] = (locs, max_d)

# ============================================================
# Step 1: Handle Tachikawa specially
# Wakabasaki (OR Main + Toukai Main, same loc) -> Tachikawa
# Old Tachikawa (OR Main) -> OR Tachikawa
# Old Tachikawa (Toukai Main) -> Toukai Tachikawa
# ============================================================
renames = []  # (path, table, fid, old_name, new_name)

# Find Wakabasaki stations
for s in all_stations:
    if s['name'] == 'Wakabasaki':
        renames.append((s['path'], s['table'], s['fid'], 'Wakabasaki', 'Tachikawa'))

# Find old Tachikawa stations (not the new one)
for name, (locs, max_d) in separated.items():
    if name != 'Tachikawa': continue
    for s in locs:
        if s['sys'] == 'OR' and s['line'] == 'OR Main Line':
            renames.append((s['path'], s['table'], s['fid'], 'Tachikawa', 'Akihara'))
        elif s['sys'] == 'Private' and 'Toukai' in s['line']:
            renames.append((s['path'], s['table'], s['fid'], 'Tachikawa', 'Tsubakihara'))

# ============================================================
# Step 2: For other separated stations, add company prefix
# Rule: highest priority system keeps plain name, others get prefix
# ============================================================
for name, (locs, max_d) in sorted(separated.items()):
    if name == 'Tachikawa': continue  # already handled

    # Find the highest priority station (keeps plain name)
    best = max(locs, key=lambda s: sys_priority(s['sys']))

    # For others, add company prefix
    for s in locs:
        if s is best: continue
        if s['sys'] == 'OR':
            new_name = f'OR {name}'
        elif s['sys'] == 'Metro':
            new_name = f'Metro {name}'
        elif s['sys'] == 'Private':
            company = get_company(s['line'])
            if company:
                new_name = f'{company} {name}'
            else:
                new_name = f'Private {name}'
        else:
            continue

        # Don't rename if the new name would be the same as old
        if new_name != name:
            renames.append((s['path'], s['table'], s['fid'], name, new_name))

# ============================================================
# Step 3: Apply renames
# ============================================================
# Group by GeoPackage for efficient updates
by_gpkg = defaultdict(list)
for path, table, fid, old, new in renames:
    by_gpkg[(path, table)].append((fid, old, new))

applied = 0
for (path, table), changes in by_gpkg.items():
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    for fid, old, new in changes:
        cur.execute(f'UPDATE "{table}" SET name_en = ? WHERE fid = ?', (new, fid))
        applied += cur.rowcount
    conn.commit()
    conn.close()

# ============================================================
# Step 4: Print results
# ============================================================
print(f"{'='*60}")
print(f"TOTAL RENAMES APPLIED: {applied}")
print(f"{'='*60}")

# Group by reason
tachikawa_changes = [r for r in renames if r[3] in ('Wakabasaki', 'Tachikawa')]
other_changes = [r for r in renames if r[3] not in ('Wakabasaki', 'Tachikawa')]

print(f"\n--- TACHIKAWA ({len(tachikawa_changes)}) ---")
for path, table, fid, old, new in sorted(tachikawa_changes, key=lambda x: x[4]):
    print(f"  {old:20s} -> {new}")

print(f"\n--- OTHER SEPARATED STATIONS ({len(other_changes)}) ---")
for path, table, fid, old, new in sorted(other_changes, key=lambda x: (x[3], x[4])):
    # Find the distance for this station
    dist = ""
    if old in separated:
        locs, max_d = separated[old]
        dist = f"({max_d:.1f} km)"
    print(f"  {old:20s} -> {new:30s} {dist}")
