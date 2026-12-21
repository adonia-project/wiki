import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Maritime port names for the Port Line (P)
# All in Minato ward, should depict a port in Okami
# 
# P01: Port entrance / gateway
# P02: A pier or dock area
# P03: A wharf or harbor area
# P04: Kitanada (keep — hub with B line, tag with (P))
# P05: A maritime area
# P06: A maritime area
# P07: A maritime area
# P08: A maritime area (terminus, connects to M line Iyonada)

# Maritime name pool — evoking a working port city
# Drawing from real Japanese port terminology
renames = {
    'P01': ('Minato-misaki', '港岬'),         # Port Cape — entrance to the port
    'P02': ('Funa-hashi', '船橋'),             # Ship Bridge — pier/dock area  
    'P03': ('Funamachi', '船町'),              # Boat Town — wharf district
    'P04': ('Kitanada (P)', '北潟'),           # Keep — hub with B line, add (P) tag
    'P05': ('Kaisui-bashi', '海水橋'),         # Saltwater Bridge — maritime junction
    'P06': ('Hokko-machi', '貿易港町'),         # Trade Port Town — dockyards
    'P07': ('Shio-machi', '潮町'),             # Tide Town — waterfront
    'P08': ('Iyonada (P)', '伊予灘'),          # Sea of Iyo — terminus, hub with M line
}

print("=== RENAMING P LINE STATIONS ===")
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() != 'P':
        continue
    sid = str(row.get('station_id', '')).strip()
    old_name = str(row.get('name_en', '')).strip()
    
    if sid in renames:
        new_en, new_jp = renames[sid]
        stations.at[idx, 'name_en'] = new_en
        stations.at[idx, 'name_jp'] = new_jp
        print(f"  {sid}: {old_name} -> {new_en}")
    else:
        print(f"  {sid}: {old_name} (no change)")

# Print final P line
print(f"\n=== FINAL P LINE ===")
p_final = stations[stations['line_code'].astype(str).str.strip() == 'P'].sort_values('sequence')
for _, row in p_final.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:50s}  {ward:15s}  ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Check hub status
print(f"\n=== HUB STATUS ===")
for _, row in p_final.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    pt = row.geometry
    
    nearby = []
    for _, other in stations.iterrows():
        other_lc = str(other.get('line_code', '')).strip()
        if other_lc == 'P':
            continue
        other_ward = str(other.get('ward', '')).strip()
        d = other.geometry.distance(pt) * 111000
        if d <= 300 and other_ward == ward:
            nearby.append((other_lc, other['station_id'], other['name_en'], d))
    
    if nearby:
        print(f"  {sid} {name}:")
        for lc, osid, oname, d in nearby:
            print(f"    {lc} {osid}: '{oname}' ({d:.0f}m)")

# Duplicates
print(f"\n=== DUPLICATES ===")
dups = p_final[p_final.duplicated(subset=['name_en'], keep=False)]
if len(dups) > 0:
    for _, row in dups.sort_values('name_en').iterrows():
        print(f"  {row['station_id']}: {row['name_en']}")
else:
    print("  None!")

stations.to_file(path, driver='GPKG')
print("\nSaved")
