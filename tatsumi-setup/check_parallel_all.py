import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')

def dk(p1, p2):
    dx = (p1.x - p2.x) * 106.5
    dy = (p1.y - p2.y) * 111.0
    return math.sqrt(dx*dx + dy*dy)

main = or_s[or_s['line_name'] == 'OR Main Line'].sort_values('sequence').reset_index(drop=True)
loop = or_s[or_s['line_name'] == 'OR Okami Loop Line'].sort_values('sequence').reset_index(drop=True)
iwashi = or_s[or_s['line_name'] == 'OR Iwashi Line'].sort_values('sequence').reset_index(drop=True)

# Show the geographic layout of each line near Okami (first 10 stations)
print("=== OR MAIN LINE (first 10 stations, geographic order by sequence) ===")
for _, r in main.head(10).iterrows():
    print(f"  seq={int(r['sequence']):>2}  {r['name_en']:<25s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})")

print("\n=== OR LOOP LINE (all 15 stations) ===")
for _, r in loop.iterrows():
    print(f"  seq={int(r['sequence']):>2}  {r['name_en']:<25s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})")

print("\n=== OR IWASHI LINE (first 5 stations) ===")
for _, r in iwashi.head(5).iterrows():
    print(f"  seq={int(r['sequence']):>2}  {r['name_en']:<25s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})")

# All pairs within 1.5km between Main and Loop
print("\n\n=== ALL PAIRS WITHIN 1.5km (Main x Loop) ===")
for _, r1 in main.iterrows():
    for _, r2 in loop.iterrows():
        d = dk(r1.geometry, r2.geometry)
        if d < 1.5:
            print(f"  Main {int(r1['sequence']):>2} {r1['name_en']:<25s} <-> Loop {int(r2['sequence']):>2} {r2['name_en']:<25s}  d={d:.3f}km")

print("\n=== ALL PAIRS WITHIN 1.5km (Main x Iwashi) ===")
for _, r1 in main.iterrows():
    for _, r2 in iwashi.iterrows():
        d = dk(r1.geometry, r2.geometry)
        if d < 1.5:
            print(f"  Main {int(r1['sequence']):>2} {r1['name_en']:<25s} <-> Iwashi {int(r2['sequence']):>2} {r2['name_en']:<25s}  d={d:.3f}km")

print("\n=== ALL PAIRS WITHIN 1.5km (Loop x Iwashi) ===")
for _, r1 in loop.iterrows():
    for _, r2 in iwashi.iterrows():
        d = dk(r1.geometry, r2.geometry)
        if d < 1.5:
            print(f"  Loop {int(r1['sequence']):>2} {r1['name_en']:<25s} <-> Iwashi {int(r2['sequence']):>2} {r2['name_en']:<25s}  d={d:.3f}km")
