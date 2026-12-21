import re
import math

# Read the SVG
with open(r'B:\02_GIT CONNECTED\wiki\prefectures_wikipedia_style.svg', 'r', encoding='utf-8') as f:
    content = f.read()

SVG_W = 2002.689
SVG_H = 1782.483
IMG_W = 850
SCALE = IMG_W / SVG_W  # 0.4244

# Parse all polygons
all_polys = re.findall(r'<polygon([^>]*)>', content)
poly_data = []
for i, p in enumerate(all_polys):
    points_match = re.search(r'points="([^"]*)"', p)
    if not points_match:
        continue
    pts_str = points_match.group(1)
    coords = pts_str.split()
    xs = []
    ys = []
    for j in range(0, len(coords)-1, 2):
        try:
            xs.append(float(coords[j]))
            ys.append(float(coords[j+1]))
        except:
            pass
    if xs and ys:
        cx = sum(xs) / len(xs)
        cy = sum(ys) / len(ys)
        area = len(xs)
        poly_data.append({
            'idx': i,
            'cx': cx, 'cy': cy,
            'area': area,
            'min_x': min(xs), 'max_x': max(xs),
            'min_y': min(ys), 'max_y': max(ys),
        })

# Now let's identify the 3 main islands by finding the largest connected landmasses
# Harujima: polygons with cy < 600
# Ishijima: polygons with 600 <= cy < 1100
# Yagikoshu: polygons with cy >= 1100

# For each island, let's find sub-regions by clustering
# The key is to find where each prefecture sits

# Let me read the GIS CSV files to get the actual polygon boundaries
# The GIS files are in the virtual filesystem, but let me try to read them from the known path

import os
gis_dir = r'B:\02_GIT CONNECTED\wiki\articles\GIS Folder'
if os.path.exists(gis_dir):
    print(f"GIS directory exists: {gis_dir}")
    for f in os.listdir(gis_dir):
        print(f"  {f}")
else:
    print(f"GIS directory not found at {gis_dir}")
    # Try alternative paths
    alt_paths = [
        r'B:\02_GIT CONNECTED\wiki\GIS Folder',
        r'C:\Users\Carl\Documents\GIS Folder',
    ]
    for p in alt_paths:
        if os.path.exists(p):
            print(f"Found at: {p}")
            break
    else:
        print("GIS directory not found in any location")

# Let me try a different approach - use the SVG structure to identify prefecture regions
# I'll look at the gaps between polygon clusters to identify prefecture boundaries

# For Harujima, let's find the main clusters
harujima = [p for p in poly_data if p['cy'] < 600]
print(f"\nHarujima: {len(harujima)} polygons")

# Find the main x-axis clusters in Harujima
# Looking at the data, there seem to be 2 main landmasses:
# Western (x ~ 100-400) and Eastern (x ~ 600-900)
west_h = [p for p in harujima if p['cx'] < 450]
east_h = [p for p in harujima if p['cx'] >= 450]

print(f"  Western Harujima: {len(west_h)} polygons")
print(f"  Eastern Harujima: {len(east_h)} polygons")

# Compute bounding boxes for each sub-region
for name, polys in [("Western Harujima", west_h), ("Eastern Harujima", east_h)]:
    if polys:
        min_x = min(p['min_x'] for p in polys)
        max_x = max(p['max_x'] for p in polys)
        min_y = min(p['min_y'] for p in polys)
        max_y = max(p['max_y'] for p in polys)
        cx = sum(p['cx'] * p['area'] for p in polys) / sum(p['area'] for p in polys)
        cy = sum(p['cy'] * p['area'] for p in polys) / sum(p['area'] for p in polys)
        print(f"  {name}: bbox=({min_x:.0f},{min_y:.0f})-({max_x:.0f},{max_y:.0f}), centroid=({cx:.0f},{cy:.0f})")

# For Ishijima
ishijima = [p for p in poly_data if 600 <= p['cy'] < 1100]
print(f"\nIshijima: {len(ishijima)} polygons")

# Find sub-regions in Ishijima
# Western (x ~ 150-500) and Eastern (x ~ 500-1100)
west_i = [p for p in ishijima if p['cx'] < 500]
east_i = [p for p in ishijima if p['cx'] >= 500]

print(f"  Western Ishijima: {len(west_i)} polygons")
print(f"  Eastern Ishijima: {len(east_i)} polygons")

for name, polys in [("Western Ishijima", west_i), ("Eastern Ishijima", east_i)]:
    if polys:
        min_x = min(p['min_x'] for p in polys)
        max_x = max(p['max_x'] for p in polys)
        min_y = min(p['min_y'] for p in polys)
        max_y = max(p['max_y'] for p in polys)
        cx = sum(p['cx'] * p['area'] for p in polys) / sum(p['area'] for p in polys)
        cy = sum(p['cy'] * p['area'] for p in polys) / sum(p['area'] for p in polys)
        print(f"  {name}: bbox=({min_x:.0f},{min_y:.0f})-({max_x:.0f},{max_y:.0f}), centroid=({cx:.0f},{cy:.0f})")

# For Yagikoshu
yagikoshu = [p for p in poly_data if p['cy'] >= 1100]
print(f"\nYagikoshu: {len(yagikoshu)} polygons")

# Find sub-regions
# The Yagikoshu polygons span x ~ 880-1914
# Let's split into western (x < 1400) and eastern (x >= 1400)
west_y = [p for p in yagikoshu if p['cx'] < 1400]
east_y = [p for p in yagikoshu if p['cx'] >= 1400]

print(f"  Western Yagikoshu: {len(west_y)} polygons")
print(f"  Eastern Yagikoshu: {len(east_y)} polygons")

for name, polys in [("Western Yagikoshu", west_y), ("Eastern Yagikoshu", east_y)]:
    if polys:
        min_x = min(p['min_x'] for p in polys)
        max_x = max(p['max_x'] for p in polys)
        min_y = min(p['min_y'] for p in polys)
        max_y = max(p['max_y'] for p in polys)
        cx = sum(p['cx'] * p['area'] for p in polys) / sum(p['area'] for p in polys)
        cy = sum(p['cy'] * p['area'] for p in polys) / sum(p['area'] for p in polys)
        print(f"  {name}: bbox=({min_x:.0f},{min_y:.0f})-({max_x:.0f},{max_y:.0f}), centroid=({cx:.0f},{cy:.0f})")

# Now let me try to match the current Image label coordinates to SVG positions
# and see which ones are wrong

# Current coordinates from the template:
current_labels = [
    ("Aomori", -669, -685),
    ("Oita", -767, -605),
    ("Kii", -619, -594),
    ("Sakai", -508, -592),
    ("Mutsu", -571, -584),
    ("Uruwa", -572, -528),
    ("Mizuno", -536, -526),
    ("Nagato", -501, -509),
    ("Kagami", -535, -502),
    ("Obama", -444, -481),
    ("Nagayama", -454, -456),
    ("Ise", -400, -445),
    ("Mito", -403, -432),
    ("Kurosaki", -439, -428),
    ("Seto", -410, -398),
    ("Toyozawa", -395, -416),
    ("Mie", -356, -415),
    ("Saitama", -292, -383),
    ("Kochi", -259, -382),
    ("Okayama", -218, -369),
    ("Shiogami", -299, -358),
    ("Tosa", -183, -353),
    ("Naruto", -196, -339),
    ("Suzuka", -360, -316),
    ("Hirogawa", -166, -312),
    ("Ishiwara", -198, -298),
    ("Kofu", -155, -284),
    ("Okazaki", -116, -271),
    ("Fukushima", -76, -263),
    ("Tokuyama", -125, -261),
    ("Yonezawa", -89, -248),
    ("Okami", -103, -243),
    ("Tachibara", -331, -235),
    ("Akita", -66, -233),
    ("Miyagi", -23, -233),
    ("Yamagata", -97, -232),
    ("Kiso", -361, -227),
    ("Shimabara", -332, -213),
    ("Haruno", -360, -189),
    ("Iwate", -58, -185),
    ("Ehime", -325, -184),
    ("Tochigi", -341, -161),
    ("Shiga", -325, -159),
    ("Noto", -357, -157),
    ("Ishijima", -346, -139),
    ("Gunma", -319, -136),
    ("Aizawa", -312, -118),
    ("Ogasawara", -246, -32),
]

# Convert current Image label coords to SVG coordinates
# left = |x| - 6, top = |y| - 8
# px_x = |x| - 6, px_y = |y| - 8
# svg_x = px_x / SCALE, svg_y = px_y / SCALE

print("\n\nCurrent label positions in SVG coordinates:")
print(f"{'Prefecture':>15} {'Img Left':>8} {'Img Top':>8} {'SVG X':>8} {'SVG Y':>8} {'Island':>10}")
for name, x, y in current_labels:
    left = abs(x) - 6
    top = abs(y) - 8
    svg_x = left / SCALE
    svg_y = top / SCALE
    # Determine which island this falls in
    if svg_y < 600:
        island = "Harujima"
    elif svg_y < 1100:
        island = "Ishijima"
    else:
        island = "Yagikoshu"
    print(f"{name:>15} {left:>8.0f} {top:>8.0f} {svg_x:>8.0f} {svg_y:>8.0f} {island:>10}")
