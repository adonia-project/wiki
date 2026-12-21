import geopandas as gpd
import sys, math, re
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')

print(f"OR Stations: {len(or_s)}")
print(f"Lines: {or_s['line_name'].unique().tolist()}")
print()

def dk(p1, p2):
    dx = (p1.x - p2.x) * 106.5
    dy = (p1.y - p2.y) * 111.0
    return math.sqrt(dx*dx + dy*dy)

# Check the three specific lines
target_lines = ['OR Main Line', 'OR Okami Loop Line', 'OR Iwashi Line']

for line in target_lines:
    subset = or_s[or_s['line_name'] == line].sort_values('sequence')
    print(f"\n=== {line} ({len(subset)} stations) ===")
    for _, r in subset.iterrows():
        print(f"  seq={int(r['sequence']):>3}  {r['name_en']:<30s}  ({r.geometry.y:.4f}, {r.geometry.x:.4f})")

# Check for parallel lines — stations from different OR lines that are close
print("\n\n=== CROSS-LINE PROXIMITY (<200m) ===")
lines_data = {}
for line in target_lines:
    lines_data[line] = or_s[or_s['line_name'] == line].sort_values('sequence').reset_index(drop=True)

for l1 in target_lines:
    for l2 in target_lines:
        if l1 >= l2:
            continue
        close_pairs = []
        for _, r1 in lines_data[l1].iterrows():
            for _, r2 in lines_data[l2].iterrows():
                d = dk(r1.geometry, r2.geometry)
                if d < 0.2:  # <200m
                    close_pairs.append((r1['name_en'], r2['name_en'], d, r1['sequence'], r2['sequence']))
        if close_pairs:
            print(f"\n  {l1} x {l2}: {len(close_pairs)} close pairs")
            for n1, n2, d, s1, s2 in close_pairs:
                match = "SAME" if n1 == n2 else "DIFF"
                print(f"    {n1:<25s} (seq={int(s1):>3})  <->  {n2:<25s} (seq={int(s2):>3})  d={d:.3f}km  [{match}]")
        else:
            print(f"\n  {l1} x {l2}: no close pairs")
