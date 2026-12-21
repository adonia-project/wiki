import geopandas as gpd
import sys, re
sys.stdout.reconfigure(encoding='utf-8')

stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

# Strip line tags from hub names
# Pattern: station name followed by (X) where X is a 1-2 char line code
# e.g. "Otemachi (M)" -> "Otemachi", "Hiiragi-cho (T)" -> "Hiiragi-cho"

print("=== STRIPPING LINE TAGS FROM HUB NAMES ===\n")

for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    
    # Check if name ends with a line tag like (M), (B), (A), (T), (H), etc.
    match = re.match(r'^(.+)\s+\([A-Z]{1,2}\)$', name)
    if match:
        clean_name = match.group(1)
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        # But keep "Gakushuin-mae" part if it's in parentheses as part of the actual name
        # Aoi (Gakushuin-mae) (M) -> Aoi (Gakushuin-mae)
        # Check if there's a second parenthesis
        if clean_name.endswith(')') and '(' in clean_name:
            # This might be something like "Aoi (Gakushuin-mae)" 
            # Check if the inner parens are a line tag or a real name part
            inner_match = re.match(r'^(.+)\s+\([A-Z]{1,2}\)$', clean_name)
            if inner_match:
                # Strip again
                clean_name = inner_match.group(1)
        
        print(f"  {line:45s} s{seq:02d}  {name} -> {clean_name}")
        stations.at[idx, 'name_en'] = clean_name

# Also check for non-hub stations that might have picked up tags
print("\n=== CHECKING NON-HUB STATIONS FOR TAGS ===\n")
found = False
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    match = re.match(r'^(.+)\s+\([A-Z]{1,2}\)$', name)
    if match:
        clean_name = match.group(1)
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        print(f"  {line:45s} s{seq:02d}  {name} -> {clean_name}")
        stations.at[idx, 'name_en'] = clean_name
        found = True
if not found:
    print("  None found")

# Save
stations.to_file(stations_path, layer='Private Railways Stations', driver='GPKG')
print(f"\nSaved to {stations_path}")

# Print final hub list
print("\n=== FINAL HUB LIST (clean names) ===\n")
for idx, row in stations.iterrows():
    if row.get('is_hub'):
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        name = str(row.get('name_en', '')).strip()
        or_name = str(row.get('or_interchange', '')).strip() if row.get('or_interchange') else ''
        metro_name = str(row.get('metro_interchange', '')).strip() if row.get('metro_interchange') else ''
        metro_id = str(row.get('metro_id', '')).strip() if row.get('metro_id') else ''
        
        conn = ''
        if or_name:
            conn += f"OR={or_name} "
        if metro_name:
            conn += f"Metro={metro_id} {metro_name}"
        
        print(f"  {line:45s} s{seq:02d}  {name:30s}  {conn}")
