import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

or_lines = gpd.read_file(base + r'\OR Railways\Okami City Netwrok.gpkg')
priv_lines = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS.gpkg', layer='01_OKAMI PRIVATE RAILWAYS')
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

def line_length_km(geom):
    if geom.geom_type == 'LineString':
        total = 0
        coords = list(geom.coords)
        for i in range(1, len(coords)):
            dx = (coords[i][0] - coords[i-1][0]) * 106.5
            dy = (coords[i][1] - coords[i-1][1]) * 111.0
            total += math.sqrt(dx**2 + dy**2)
        return total
    elif geom.geom_type == 'MultiLineString':
        return sum(line_length_km(g) for g in geom.geoms)
    return 0

# ============================================================
# Check OR lines for duplicates
# ============================================================
print("=== OR LINES — ALL ENTRIES ===\n")
for _, row in or_lines.iterrows():
    name = str(row.get('Line Name', '')).strip()
    length = line_length_km(row.geometry)
    n_stations = len(or_s[or_s['line_name'] == name])
    print(f"  {name:<45s} {length:>6.1f} km  {n_stations:>3d} stations  geom_type={row.geometry.geom_type}")

# ============================================================
# Check private lines and their terminus stations
# ============================================================
print("\n=== PRIVATE LINES — TERMINUS STATIONS ===\n")

for _, row in priv_lines.iterrows():
    name = str(row.get('line_name', '')).strip()
    length = line_length_km(row.geometry)
    stations = priv[priv['line_name'] == name].sort_values('sequence')
    if len(stations) > 0:
        first = str(stations.iloc[0].get('name_en', '')).strip()
        last = str(stations.iloc[-1].get('name_en', '')).strip()
        print(f"  {name:<40s} {length:>6.1f} km  {len(stations):>3d} stations  {first} → {last}")

# ============================================================
# Check which private lines serve each destination city
# ============================================================
print("\n=== PRIVATE STATIONS AT DESTINATION CITIES ===\n")

destinations = ['Akita', 'Akitashi', 'Yamagata', 'Hon-Yamagata', 'Fukushima', 
                'Yonezawa', 'Okazaki', 'Tokuyama']

for dest in destinations:
    matches = priv[priv['name_en'].str.contains(dest, na=False, case=False)]
    if len(matches) > 0:
        print(f"  {dest}:")
        for _, s in matches.iterrows():
            print(f"    {s.get('name_en',''):<30s} line={s.get('line_name','')}")
    
    or_matches = or_s[or_s['name_en'].str.contains(dest, na=False, case=False)]
    if len(or_matches) > 0:
        print(f"  {dest} (OR):")
        for _, s in or_matches.iterrows():
            print(f"    {s.get('name_en',''):<30s} line={s.get('line_name','')}  dist_chuo={s.get('dist_from_chuo_km',0):.1f}km")
