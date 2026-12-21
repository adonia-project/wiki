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

# Check all pairs between Main and Loop within 1km
print("=== MAIN LINE x LOOP LINE: pairs within 1km ===")
for _, r1 in main.iterrows():
    for _, r2 in loop.iterrows():
        d = dk(r1.geometry, r2.geometry)
        if d < 1.0:
            match = "SAME NAME" if r1['name_en'] == r2['name_en'] else "DIFFERENT"
            print(f"  Main seq={int(r1['sequence']):>2} {r1['name_en']:<25s} <-> Loop seq={int(r2['sequence']):>2} {r2['name_en']:<25s}  d={d:.3f}km  [{match}]")

# Check all pairs between Main and Iwashi within 1km
print("\n=== MAIN LINE x IWASHI LINE: pairs within 1km ===")
for _, r1 in main.iterrows():
    for _, r2 in iwashi.iterrows():
        d = dk(r1.geometry, r2.geometry)
        if d < 1.0:
            match = "SAME NAME" if r1['name_en'] == r2['name_en'] else "DIFFERENT"
            print(f"  Main seq={int(r1['sequence']):>2} {r1['name_en']:<25s} <-> Iwashi seq={int(r2['sequence']):>2} {r2['name_en']:<25s}  d={d:.3f}km  [{match}]")

# Check Loop x Iwashi within 1km
print("\n=== LOOP LINE x IWASHI LINE: pairs within 1km ===")
for _, r1 in loop.iterrows():
    for _, r2 in iwashi.iterrows():
        d = dk(r1.geometry, r2.geometry)
        if d < 1.0:
            match = "SAME NAME" if r1['name_en'] == r2['name_en'] else "DIFFERENT"
            print(f"  Loop seq={int(r1['sequence']):>2} {r1['name_en']:<25s} <-> Iwashi seq={int(r2['sequence']):>2} {r2['name_en']:<25s}  d={d:.3f}km  [{match}]")
