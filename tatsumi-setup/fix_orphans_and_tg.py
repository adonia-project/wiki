import geopandas as gpd
import sys
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'
muni_gpkg = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\MUNICIPAL BORDERS BASE\OKMUN_Okaiken_Prefectures_Table_ISO_OK-01.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)
wards = gpd.read_file(wards_path)
muni = gpd.read_file(muni_gpkg)

def get_ward(pt):
    for _, wrow in wards.iterrows():
        if pt.within(wrow.geometry) or pt.touches(wrow.geometry):
            return wrow['ward']
    for _, mrow in muni.iterrows():
        if pt.within(mrow.geometry) or pt.touches(mrow.geometry):
            return mrow['Name']
    return 'Unknown'

# ============================================================
# 1. ASSIGN 4 ORPHANED STATIONS
# ============================================================
print("=== ASSIGNING ORPHANED STATIONS ===")

g_line = lines[lines['letter code'].astype(str).str.strip() == 'G'].iloc[0].geometry
s_line_geom = lines[lines['letter code'].astype(str).str.strip() == 'S'].iloc[0].geometry
n_line_geom = lines[lines['letter code'].astype(str).str.strip() == 'N'].iloc[0].geometry

orphan_fixes = []
for idx, row in stations.iterrows():
    lc = str(row.get('line_code', '')).strip()
    sid = str(row.get('station_id', '')).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    
    # Orphaned: no line_code or line_code is None/nan
    if lc == 'None' or lc == 'nan' or lc == '' or lc == 'None':
        pt = row.geometry
        # Find nearest line
        best_line = None
        best_dist = 999
        for _, lrow in lines.iterrows():
            d = pt.distance(lrow.geometry)
            if d < best_dist:
                best_dist = d
                best_line = str(lrow['letter code']).strip()
        
        dist_m = best_dist * 111000
        ward = get_ward(pt)
        
        print(f"  ORPHAN: {name} ({pt.y:.5f}, {pt.x:.5f}) -> line {best_line} ({dist_m:.0f}m), ward={ward}")
        orphan_fixes.append((idx, best_line, ward))

# Apply orphan fixes
for idx, new_lc, ward in orphan_fixes:
    stations.at[idx, 'line_code'] = new_lc
    stations.at[idx, 'ward'] = ward
    # Give it a proper name if it's None
    if str(stations.at[idx, 'name_en']).strip() == 'None' or str(stations.at[idx, 'name_en']).strip() == '':
        # Generate a name based on ward
        ward_name = ward
        name_pool = {
            'Tatara': ('Kita-Tatara', '北多々良'),
            'Sakura': ('Sakura-bashi', '桜橋'),
            'Nishi': ('Nishi-guchi', '西口'),
            'Sugamo': ('Sugamo-minami', '巣鴨南'),
            'Kita': ('Kita-shinmachi', '北新町'),
        }
        if ward_name in name_pool:
            en, jp = name_pool[ward_name]
            stations.at[idx, 'name_en'] = en
            stations.at[idx, 'name_jp'] = jp
            print(f"  NAMED: {en} ({ward_name})")

# ============================================================
# 2. INVESTIGATE T STATIONS ON G LINE
# ============================================================
print("\n=== INVESTIGATING T STATIONS ON G LINE ===")

g_geom = lines[lines['letter code'].astype(str).str.strip() == 'G'].iloc[0].geometry
t_geom = lines[lines['letter code'].astype(str).str.strip() == 'T'].iloc[0].geometry

# For each T station, check distance to G line and T line
# If it's on G (within 50m) and far from T (>500m), reassign to G
t_on_g = []
for idx, row in stations.iterrows():
    lc = str(row.get('line_code', '')).strip()
    if lc != 'T':
        continue
    
    pt = row.geometry
    dist_t = pt.distance(t_geom) * 111000
    dist_g = pt.distance(g_geom) * 111000
    
    if dist_g < 50 and dist_t > 500:
        sid = str(row.get('station_id', '')).strip()
        name = str(row.get('name_en', '')).strip()
        ward = str(row.get('ward', '')).strip()
        t_on_g.append((idx, sid, name, ward, dist_t, dist_g))
        print(f"  REASSIGN: {sid} {name} ({ward}) — T:{dist_t:.0f}m G:{dist_g:.0f}m -> G")

# Reassign these stations to G line
print(f"\n{len(t_on_g)} stations reassigning from T to G")

for idx, sid, name, ward, dist_t, dist_g in t_on_g:
    stations.at[idx, 'line_code'] = 'G'

# ============================================================
# 3. RENUMBER ALL LINES
# ============================================================
print("\n=== RENUMBERING ALL LINES ===")
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    mask = stations['line_code'].astype(str).str.strip() == lc
    line_indices = stations[mask].sort_values('sequence').index
    count = len(line_indices)
    for new_seq, idx in enumerate(line_indices, 1):
        stations.at[idx, 'sequence'] = new_seq
        stations.at[idx, 'station_id'] = f'{lc}{new_seq:02d}'
    print(f"  {lc}: {count} stations")

# ============================================================
# 4. VERIFY
# ============================================================
print("\n=== VERIFICATION ===")

# Check for orphans again
orphans = 0
for idx, row in stations.iterrows():
    lc = str(row.get('line_code', '')).strip()
    if lc == 'None' or lc == 'nan' or lc == '':
        orphans += 1
        print(f"  STILL ORPHANED: {row.get('name_en', '')} ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

if orphans == 0:
    print("  No orphans remaining!")

# Check for duplicates on same line
print("\n=== DUPLICATES ===")
found = False
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc]
    dups = line_st[line_st.duplicated(subset=['name_en'], keep=False)]
    if len(dups) > 0:
        found = True
        for _, row in dups.sort_values('name_en').iterrows():
            print(f"  {lc}: {row['name_en']} ({row['station_id']})")
if not found:
    print("  None!")

# Station counts
print(f"\nTotal: {len(stations)} stations")
stations.to_file(path, driver='GPKG')
print("Saved")
