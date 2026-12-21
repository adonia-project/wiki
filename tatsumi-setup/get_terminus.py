import sys, json, re, requests; sys.stdout.reconfigure(encoding='utf-8')
import geopandas as gpd

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Get line terminus info from GIS
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')

# Metro line terminus
print("=== METRO LINE TERMINUS ===")
for lc in ['M','C','S']:
    sub = metro[metro['line_code'] == lc].sort_values('sequence')
    if len(sub) > 0:
        print(f"  {lc}: first={sub.iloc[0]['name_en']} seq={sub.iloc[0]['sequence']} last={sub.iloc[-1]['name_en']} seq={sub.iloc[-1]['sequence']}")

# OR line terminus
print("\n=== OR LINE TERMINUS ===")
for ln in ['OR Main Line', 'OR Okami Loop Line']:
    sub = or_s[or_s['line_name'] == ln]
    if len(sub) > 0:
        print(f"  {ln}: {len(sub)} stations")
        # Sort by sequence if available
        if 'sequence' in sub.columns:
            sub = sub.sort_values('sequence')
        print(f"    first={sub.iloc[0]['name_en']} last={sub.iloc[-1]['name_en']}")

# Private line terminus
print("\n=== PRIVATE LINE TERMINUS ===")
for ln in ['Fukukyu Fukushima Line', 'Matsubara Electric Railway Senri Line']:
    sub = priv[priv['line_name'] == ln]
    if len(sub) > 0:
        if 'dist_along_line_km' in sub.columns:
            sub = sub.sort_values('dist_along_line_km')
        print(f"  {ln}: {len(sub)} stations first={sub.iloc[0]['name_en']} last={sub.iloc[-1]['name_en']}")

# Get bounds of Okaiken for location map template
prefs = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Okaiken Prefectures 20260608.shp')
bounds = prefs.total_bounds  # [minx, miny, maxx, maxy]
print(f"\n=== OKAIKEN BOUNDS ===")
print(f"  min_lon={bounds[0]:.4f} min_lat={bounds[1]:.4f} max_lon={bounds[2]:.4f} max_lat={bounds[3]:.4f}")

# Okami Chuo coordinates
chuo_or = or_s[or_s['name_en'] == 'Okami Chuo']
print(f"\n=== OKAMI CHUO COORDS ===")
print(f"  lon={chuo_or.iloc[0].geometry.x:.6f} lat={chuo_or.iloc[0].geometry.y:.6f}")
