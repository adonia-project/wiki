import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

s_line = stations[stations['line_code'].astype(str).str.strip() == 'S'].sort_values('sequence')
print(f"=== SHITAYANAGI LINE (S) — {len(s_line)} stations ===\n")
for _, row in s_line.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    lat = row.geometry.y
    lon = row.geometry.x
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:45s}  {ward:15s}  ({lat:.5f}, {lon:.5f})")

# Check for issues
print("\n=== ISSUES ===")

# 1. Check for duplicate names
dups = s_line[s_line.duplicated(subset=['name_en'], keep=False)]
if len(dups) > 0:
    print("  DUPLICATE NAMES:")
    for _, row in dups.sort_values('name_en').iterrows():
        print(f"    {row['station_id']}: {row['name_en']}")
else:
    print("  No duplicate names")

# 2. Check spacing between consecutive stations
print("\n  STATION SPACING:")
coords = [(row.geometry.x, row.geometry.y) for _, row in s_line.iterrows()]
for i in range(len(coords)-1):
    dx = coords[i+1][0] - coords[i][0]
    dy = coords[i+1][1] - coords[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    if dist_m < 500:
        row1 = s_line.iloc[i]
        row2 = s_line.iloc[i+1]
        print(f"    TOO CLOSE: seq{i+1}-{i+2}: {row1['name_en']} -> {row2['name_en']} ({dist_m:.0f}m)")
    elif dist_m > 4000:
        row1 = s_line.iloc[i]
        row2 = s_line.iloc[i+1]
        print(f"    TOO FAR: seq{i+1}-{i+2}: {row1['name_en']} -> {row2['name_en']} ({dist_m:.0f}m)")

# 3. Check for "(Line)" tags still present
print("\n  (LINE) TAGS:")
tagged = s_line[s_line['name_en'].str.contains(r'\([A-Z]\)', regex=True, na=False)]
if len(tagged) > 0:
    for _, row in tagged.iterrows():
        print(f"    {row['station_id']}: {row['name_en']}")
else:
    print("    None")

# 4. Check for "(Z)" remnants in names
print("\n  (Z) REMNANTS:")
z_remnants = s_line[s_line['name_en'].str.contains(r'\(Z\)', regex=True, na=False)]
if len(z_remnants) > 0:
    for _, row in z_remnants.iterrows():
        print(f"    {row['station_id']}: {row['name_en']}")
else:
    print("    None")

# 5. Check ward consistency
print("\n  WARD DISTRIBUTION:")
for ward in sorted(s_line['ward'].astype(str).str.strip().unique()):
    count = len(s_line[s_line['ward'].astype(str).str.strip() == ward])
    print(f"    {ward}: {count} stations")
