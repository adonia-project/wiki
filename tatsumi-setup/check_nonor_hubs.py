import geopandas as gpd
import sys, math, re
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')

def dk(p1, p2):
    dx = (p1.x - p2.x) * 106.5
    dy = (p1.y - p2.y) * 111.0
    return math.sqrt(dx*dx + dy*dy)

def base_name(n):
    return re.sub(r'\s*\([A-Z]{1,2}\)$', '', n).strip()

# The proposed merge pairs:
proposed = [
    ('Main seq2 Hozumi-Oiwake', -16.7328, 158.2163, 'OR Main Line'),
    ('Loop seq2 Yui-tani', -16.7355, 158.2211, 'OR Okami Loop Line'),
    ('Loop seq5 Kamiya-cho', -16.7291, 158.2117, 'OR Okami Loop Line'),
    ('Iwashi seq1 Kamiya-cho', -16.7291, 158.2117, 'OR Iwashi Line'),
    ('Main seq3 Motomachi', -16.7483, 158.2603, 'OR Main Line'),
    ('Loop seq6 Iroha', -16.7509, 158.2681, 'OR Okami Loop Line'),
    ('Loop seq3 Mugishima', -16.7458, 158.2521, 'OR Okami Loop Line'),
    ('Main seq4 Kairyugawa', -16.7546, 158.2778, 'OR Main Line'),
    ('Loop seq9 Takagawa', -16.7579, 158.2877, 'OR Okami Loop Line'),
    ('Main seq5 Minami Isaniwa', -16.7610, 158.2981, 'OR Main Line'),
]

print("=== NON-OR STATIONS NEAR EACH PROPOSED MERGE POINT ===\n")
for label, lat, lon, _ in proposed:
    pt = None
    from shapely.geometry import Point
    pt = Point(lon, lat)
    
    nearby = []
    for _, r in metro.iterrows():
        d = dk(r.geometry, pt)
        if d < 0.3:
            nearby.append(('Metro', r['line_code'], r['name_en'], d))
    for _, r in priv.iterrows():
        d = dk(r.geometry, pt)
        if d < 0.3:
            nearby.append(('Private', r.get('line_name', r.get('line_code', '')), r['name_en'], d))
    
    print(f"  {label}  ({lat:.4f}, {lon:.4f})")
    if nearby:
        for sys_name, line, name, d in sorted(nearby, key=lambda x: x[3]):
            print(f"    {sys_name} {line}: {name}  ({d:.3f}km)")
    else:
        print(f"    (no non-OR stations within 300m)")
    print()
