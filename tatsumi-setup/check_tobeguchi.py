import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Check Tobeguchi positions on OR Minato Line
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')
minato = or_s[or_s['line_name'] == 'OR Minato Line'].sort_values('sequence')

print("=== OR Minato Line — all stations ===")
chuo = None
for _, r in or_s.iterrows():
    if str(r.get('name_en','')).strip() == 'Okami Chuo':
        chuo = r.geometry; break

def dk(p1, p2):
    dx=(p1.x-p2.x)*106.5; dy=(p1.y-p2.y)*111.0
    return math.sqrt(dx*dx+dy*dy)

for _, r in minato.iterrows():
    d = dk(r.geometry, chuo) if chuo else 0
    print(f"  seq={r['sequence']:>5}  {str(r['name_en']):<25s}  {d:.1f}km  ({r.geometry.y:.4f}, {r.geometry.x:.4f})")

# The two Tobeguchi
tobe5 = minato[minato['sequence'] == 5].iloc[0]
tobe7 = minato[minato['sequence'] == 7].iloc[0]
print(f"\n  seq5 lat={tobe5.geometry.y:.4f}, seq7 lat={tobe7.geometry.y:.4f}")
print(f"  seq5 is {'NORTH' if tobe5.geometry.y > tobe7.geometry.y else 'SOUTH'} of seq7")
print(f"  Distance: {dk(tobe5.geometry, tobe7.geometry):.1f}km")
