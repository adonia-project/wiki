import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

print("=== ALL YONEZAWA STATIONS ===\n")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'yonezawa' in name.lower() or 'Kiku' in name:
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        kanji = str(row.get('name_jp', '')).strip()
        pt = row.geometry
        d = row.get('dist_from_chuo_km', 0)
        hub = row.get('is_hub', False)
        or_ic = str(row.get('or_interchange', '')).strip()
        print(f"  {line:38s} s{seq:02d}  {name:28s}  {kanji:16s}  ({pt.x:.4f}, {pt.y:.4f})  d={d:.1f}km  hub={hub}  or_ic={or_ic}")
