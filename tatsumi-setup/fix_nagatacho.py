import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Fix P02: Nagato-cho -> Nagata-cho (P)
print("=== FIXING P02 ===")
for idx, row in stations.iterrows():
    if str(row.get('line_code', '')).strip() == 'P' and int(row['sequence']) == 2:
        old = row['name_en']
        stations.at[idx, 'name_en'] = 'Nagata-cho (P)'
        stations.at[idx, 'name_jp'] = '永田町'
        print(f"  P02: '{old}' -> 'Nagata-cho (P)'")

# Print final P line
print(f"\n=== FINAL P LINE ===")
p_final = stations[stations['line_code'].astype(str).str.strip() == 'P'].sort_values('sequence')
for _, row in p_final.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:50s}  {ward:15s}")

# Hub check
print(f"\n=== HUBS ===")
for _, row in p_final.iterrows():
    name = str(row.get('name_en', '')).strip()
    pt = row.geometry
    ward = str(row.get('ward', '')).strip()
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
        print(f"  {row['station_id']} {name}:")
        for lc, osid, oname, d in nearby:
            print(f"    {lc} {osid}: '{oname}' ({d:.0f}m)")

stations.to_file(path, driver='GPKG')
print("\nSaved")
