import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# Find all duplicates
dup_names = stations['name_en'].value_counts()
dup_names = dup_names[dup_names > 1]

print("=== DUPLICATE ANALYSIS ===\n")

for name, count in dup_names.items():
    rows = stations[stations['name_en'] == name]
    print(f"  {name} ({count} occurrences):")
    
    # Check if they're at the same location (valid hub) or different locations (problem)
    pts = [(row['line_name'], row['sequence'], row['is_hub'], row.geometry) for _, row in rows.iterrows()]
    
    for i, (line, seq, is_hub, pt) in enumerate(pts):
        print(f"    {line:45s} s{seq:02d}  hub={is_hub}  ({pt.x:.4f}, {pt.y:.4f})")
    
    # Check distances between all pairs
    for i in range(len(pts)):
        for j in range(i+1, len(pts)):
            d = dist_km(pts[i][3], pts[j][3])
            status = "SAME LOCATION (hub valid)" if d < 0.3 else f"DIFFERENT LOCATIONS ({d:.2f}km apart) ***"
            print(f"    Distance: {status}")
    print()

# Fix actual duplicates (different locations) by renaming
print("=== FIXING DUPLICATES ===\n")

used_names = set(stations['name_en'].tolist())

for name, count in dup_names.items():
    rows = stations[stations['name_en'] == name]
    pts = [(idx, row['line_name'], row['sequence'], row['is_hub'], row.geometry) for idx, row in rows.iterrows()]
    
    # Group by location (within 0.3km)
    groups = []
    for idx, line, seq, is_hub, pt in pts:
        found_group = False
        for g in groups:
            if dist_km(pt, g[0][4]) < 0.3:
                g.append((idx, line, seq, is_hub, pt))
                found_group = True
                break
        if not found_group:
            groups.append([(idx, line, seq, is_hub, pt)])
    
    # If multiple groups, rename non-first groups
    if len(groups) > 1:
        for g_idx, group in enumerate(groups[1:], 1):
            # Generate new unique name
            base = name.split('-')[0] if '-' in name else name
            suffixes = ['-Minami', '-Kita', '-Higashi', '-Nishi', '-Chuo', '-Nishi', '-Higashi']
            for suffix in suffixes:
                new_name = base + suffix if g_idx == 1 else base + f'-{g_idx+1}'
                if new_name not in used_names:
                    break
            else:
                # Fallback
                for i in range(100):
                    new_name = f"{base}-{i+2}"
                    if new_name not in used_names:
                        break
            
            # Apply rename
            for idx, line, seq, is_hub, pt in group:
                stations.at[idx, 'name_en'] = new_name
                used_names.add(new_name)
                print(f"  Renamed {name} -> {new_name} on {line} s{seq:02d}")

# Check for remaining duplicates
dups = stations['name_en'].value_counts()
dups = dups[dups > 1]
if len(dups) > 0:
    print(f"\n  Still have {len(dups)} duplicate names:")
    for name, count in dups.items():
        rows = stations[stations['name_en'] == name]
        pts = [(row['line_name'], row['sequence'], row['is_hub'], row.geometry) for _, row in rows.iterrows()]
        print(f"    {name}:")
        for line, seq, is_hub, pt in pts:
            print(f"      {line:45s} s{seq:02d}  hub={is_hub}  ({pt.x:.4f}, {pt.y:.4f})")
else:
    print(f"\n  All {len(stations)} names are now unique!")

# Save
stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print(f"\nSaved to {stations_path}")
