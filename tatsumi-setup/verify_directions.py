import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# Find the incorrectly renamed stations and their base stations
to_check = [
    ('Yui-Minami', 'Yui-tani'),  # renamed -> original base
    ('Nagi-Minami', 'Nagi-go'),
    ('Sora-Minami', 'Sora-hara'),
    ('Kagami-Minami', 'Kagami-mori'),
    ('Sumire-Minami', 'Sumire-ba'),
    ('Wakaba-Minami', 'Wakaba-saki'),
]

print("=== DIRECTION VERIFICATION ===\n")

for renamed_name, base_name in to_check:
    renamed_rows = stations[stations['name_en'] == renamed_name]
    base_rows = stations[stations['name_en'] == base_name]
    
    if len(renamed_rows) == 0 or len(base_rows) == 0:
        print(f"  {renamed_name}: Not found")
        continue
    
    renamed_pt = renamed_rows.iloc[0].geometry
    base_pt = base_rows.iloc[0].geometry
    
    # Calculate actual direction
    dx = renamed_pt.x - base_pt.x
    dy = renamed_pt.y - base_pt.y
    
    if abs(dx) > abs(dy):
        direction = 'Higashi' if dx > 0 else 'Nishi'
        direction_jp = '東' if dx > 0 else '西'
    else:
        direction = 'Minami' if dy > 0 else 'Kita'
        direction_jp = '南' if dy > 0 else '北'
    
    d = dist_km(renamed_pt, base_pt)
    
    print(f"  {base_name} -> {renamed_name}:")
    print(f"    Base at ({base_pt.x:.4f}, {base_pt.y:.4f})")
    print(f"    Renamed at ({renamed_pt.x:.4f}, {renamed_pt.y:.4f})")
    print(f"    Actual direction: {direction} ({direction_jp})  Distance: {d:.2f}km")
    
    # Check if current suffix matches actual direction
    current_suffix = renamed_name.split('-')[-1]
    if current_suffix != direction:
        # Rename with correct suffix
        base_part = '-'.join(renamed_name.split('-')[:-1])
        if base_part == '':
            base_part = renamed_name.split('-')[0]
        
        correct_name = f"{base_part}-{direction}"
        print(f"    CORRECTING: {renamed_name} -> {correct_name}")
        
        idx = renamed_rows.index[0]
        stations.at[idx, 'name_en'] = correct_name
        
        # Update kanji
        base_kanji = str(base_rows.iloc[0].get('name_jp', '')).strip()
        # Just use base kanji + directional kanji
        new_kanji = base_kanji + direction_jp
        stations.at[idx, 'name_jp'] = new_kanji
    else:
        print(f"    Direction is correct")
    print()

# Verify no more problematic duplicates
print("=== FINAL CHECK ===\n")
dups = stations['name_en'].value_counts()
dups = dups[dups > 1]
print(f"  Remaining duplicates: {len(dups)}")
for name, count in dups.items():
    rows = stations[stations['name_en'] == name]
    pts = [(r['line_name'], r['sequence'], r.geometry) for _, r in rows.iterrows()]
    d = dist_km(pts[0][2], pts[1][2])
    status = "SAME LOCATION (valid hub)" if d < 0.3 else "DIFFERENT LOCATION (problem)"
    print(f"    {name}: {count}x  {status}")

# Save
stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print(f"\nSaved to {stations_path}")

# Print sample of named stations
print("\n=== SAMPLE NAMED STATIONS ===\n")
for idx, row in stations.head(30).iterrows():
    name_en = str(row.get('name_en', '')).strip()
    name_jp = str(row.get('name_jp', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    hub = '*' if row.get('is_hub') else ' '
    print(f"  {hub} {line[:35]:35s} s{seq:02d}  {name_en:25s}  {name_jp}")
