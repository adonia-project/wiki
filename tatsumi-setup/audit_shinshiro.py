import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Find all stations with Shinshiro in the name
print("=== ALL SHINSHIRO STATIONS ===\n")
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'shinshiro' in name.lower() or 'Shinshiro' in name:
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        kanji = str(row.get('name_jp', '')).strip()
        d = row.get('dist_from_chuo_km', 0)
        print(f"  {line:40s} s{seq:02d}  {name:30s}  {kanji:20s}  d={d:.1f}km")
