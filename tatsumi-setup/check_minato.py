import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Minato s07 is at the exact same position as Minato s05 (both at Tobeguchi hub)
# This is a duplicate on the same line. Let me check if s07 is a hub
for _, row in stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    if line == 'OR Minato Line':
        name = str(row.get('name_en', '')).strip()
        is_hub = bool(row.get('is_hub', False))
        or_ic = str(row.get('or_interchange', '')).strip()
        pt = row.geometry
        print(f"  Minato s{seq:02d}  {name:20s}  hub={is_hub}  or_ic={or_ic}  ({pt.x:.4f}, {pt.y:.4f})")
