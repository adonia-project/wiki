import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Find hub station names (appear on 2+ lines)
name_lines = {}
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    lc = str(row.get('line_code', '')).strip()
    if name not in name_lines:
        name_lines[name] = set()
    name_lines[name].add(lc)

hub_names = {name for name, lcs in name_lines.items() if len(lcs) >= 2}

print(f"Found {len(hub_names)} hub names")
print("\n=== TAGGING HUB STATIONS ===")

tagged = 0
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    lc = str(row.get('line_code', '')).strip()
    if name in hub_names:
        new_name = f"{name} ({lc})"
        stations.at[idx, 'name_en'] = new_name
        tagged += 1

print(f"Tagged {tagged} hub stations with (Line) suffix")

# Print all hubs for reference
print("\n=== ALL HUBS ===")
for name in sorted(hub_names):
    lcs = sorted(name_lines[name])
    print(f"  {name}: {', '.join(lcs)}")

stations.to_file(path, driver='GPKG')
print(f"\nSaved {len(stations)} stations")
