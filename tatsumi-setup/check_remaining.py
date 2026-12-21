import geopandas as gpd, sys, math
sys.stdout.reconfigure(encoding='utf-8')
base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')

def dk(p1, p2):
    dx=(p1.x-p2.x)*106.5; dy=(p1.y-p2.y)*111.0
    return math.sqrt(dx*dx+dy*dy)

chuo = None
for _, r in gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations').iterrows():
    if str(r.get('name_en','')).strip()=='Okami Chuo':
        chuo=r.geometry; break

# Check all stations at the hub distances where we couldn't reverse
targets = [0.6, 0.9, 1.5, 2.0, 2.7, 3.0, 3.2, 3.7, 4.4, 6.2, 7.8]
for t in targets:
    matches = []
    for _, r in metro.iterrows():
        d = dk(r.geometry, chuo) if chuo else 0
        if abs(d - t) < 0.3:
            matches.append((r.get('name_en',''), r.get('line_code',''), r.get('sequence',''), d))
    if matches:
        print(f"--- ~{t}km ---")
        for name, lc, seq, d in matches:
            print(f"  {str(name):<30s} line={str(lc):<5s} seq={str(seq):<5s} d={d:.1f}km")
        print()
