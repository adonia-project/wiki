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

# Now I need to figure out where each prefecture is on the map.
# The key insight from the Okaiken article: the archipelago makes a Y shape.
# Yagikoshu is the stem (south), splitting into Harujima (left branch) and Ishijima (right branch).

# Looking at the SVG data:
# Harujima: x 31-1381, y 9-618 (two landmasses: western x<450, eastern x>450)
# Ishijima: x 153-1157, y 561-1145 (two landmasses: western x<500, eastern x>500)
# Yagikoshu: x 877-1914, y 1077-1756 (western x<1400, eastern x>1400)

# The Y-shape: Yagikoshu is at the bottom (south), splitting into Harujima (upper-left) and Ishijima (upper-right)

# Now I need to map each prefecture to a position on the SVG.
# Since the SVG has no labels, I'll use the GIS data structure.
# The GIS CSV files have the actual polygon data per prefecture.

# Let me try to read the GIS files from the Letta virtual filesystem
# They should be accessible via the Read tool

# Actually, let me try a different approach. I'll look at the GIS CSV files
# to understand the spatial layout of each prefecture.

# The GIS files are named OK-01.csv through OK-48.csv
# Each file contains the polygon coordinates for that prefecture

# Let me try to read them from the known path
import os
import csv

# Try to find the GIS files
search_paths = [
    r'B:\02_GIT CONNECTED\wiki\articles\GIS Folder',
    r'B:\02_GIT CONNECTED\wiki\GIS Folder',
]

gis_path = None
for p in search_paths:
    if os.path.exists(p):
        gis_path = p
        break

if gis_path:
    print(f"Found GIS files at: {gis_path}")
    files = os.listdir(gis_path)
    print(f"Files: {len(files)}")
    for f in sorted(files)[:10]:
        print(f"  {f}")
else:
    print("GIS directory not found on disk. The files are in the Letta virtual filesystem.")
    print("I'll need to use the Read tool to access them.")

# Since I can't access the GIS files from Python, let me use a different approach.
# I'll compute the approximate position of each prefecture based on:
# 1. Which island it's on (determines the y-range)
# 2. Which sub-region it's in (determines the x-range)
# 3. The relative size and position within the sub-region

# Let me create a mapping based on the geography reference data
# and the SVG polygon distribution

# The key is to understand the spatial layout within each island.
# From the Okaiken article and reference data:

# HARUJIMA (northern island, SVG y < 600):
# Two landmasses:
#   Western (x 31-332, y 407-615): This is the "tail" connecting to Ishijima
#     - Contains: Tokuyama (OK-10), Yonezawa (OK-12), parts of Okami area
#   Eastern (x 529-1381, y 9-618): Main Harujima body
#     - Northern tip (y < 200): Small islands - probably Iwate, Miyagi
#     - Upper (y 200-400): Okami area, Fukushima, Yamagata, Akita
#     - Lower (y 400-600): Okazaki, connecting to western landmass

# ISHIJIMA (central island, SVG y 600-1100):
# Two landmasses:
#   Western (x 153-532, y 574-940): Western Ishijima
#     - Contains: Shimabara, Ehime, Haruno, Tachibara, Kiso, Suzuka
#   Eastern (x 441-1157, y 561-1145): Eastern Ishijima
#     - Contains: Gunma, Shiga, Ishijima, Tochigi, Aizawa, Noto, Ogasawara

# YAGIKOSHU (southern island, SVG y > 1100):
# Two landmasses:
#   Western (x 877-1485, y 1077-1701): Main Yagikoshu
#     - Contains: Mutsu, Kii, Aomori, Oita, Mizuno, Uruwa, Sakai, etc.
#   Eastern (x 1409-1914, y 1368-1756): Eastern Yagikoshu
#     - Contains: Kochi, Saitama, parts of other prefectures

# Now let me compute approximate centroids for each prefecture
# based on the sub-region it belongs to and the polygon distribution

# I'll use a systematic approach:
# 1. Divide each island into sub-regions based on the prefecture data
# 2. Compute the centroid of each sub-region from the SVG polygons
# 3. Adjust for individual prefecture positions within each sub-region

# Let me compute the centroids more precisely by using finer grid divisions

def compute_centroid(polys, x_min=None, x_max=None, y_min=None, y_max=None):
    """Compute area-weighted centroid of polygons within a bounding box"""
    if x_min is not None:
        polys = [p for p in polys if p['cx'] >= x_min]
    if x_max is not None:
        polys = [p for p in polys if p['cx'] <= x_max]
    if y_min is not None:
        polys = [p for p in polys if p['cy'] >= y_min]
    if y_max is not None:
        polys = [p for p in polys if p['cy'] <= y_max]
    if not polys:
        return None
    total_area = sum(p['area'] for p in polys)
    cx = sum(p['cx'] * p['area'] for p in polys) / total_area
    cy = sum(p['cy'] * p['area'] for p in polys) / total_area
    return (cx, cy)

# Harujima sub-regions
harujima = [p for p in poly_data if p['cy'] < 600]
h_east = [p for p in harujima if p['cx'] >= 450]
h_west = [p for p in harujima if p['cx'] < 450]

# Ishijima sub-regions
ishijima = [p for p in poly_data if 600 <= p['cy'] < 1100]
i_east = [p for p in ishijima if p['cx'] >= 500]
i_west = [p for p in ishijima if p['cx'] < 500]

# Yagikoshu sub-regions
yagikoshu = [p for p in poly_data if p['cy'] >= 1100]
y_west = [p for p in yagikoshu if p['cx'] < 1400]
y_east = [p for p in yagikoshu if p['cx'] >= 1400]

# Now let me compute approximate positions for each prefecture
# I'll use the sub-region centroids and adjust based on the prefecture's
# relative position within the sub-region

# The approach: for each prefecture, I'll estimate its SVG coordinates
# based on its sub-region and then convert to Image label coordinates

def svg_to_label(svg_x, svg_y):
    """Convert SVG coordinates to Image label x/y values"""
    img_x = svg_x * SCALE + 6
    img_y = svg_y * SCALE + 8
    return (-round(img_x), -round(img_y))

# Let me compute the prefecture positions based on the GIS data
# Since I can't access the GIS files directly, I'll use the SVG polygon
# distribution to estimate positions

# First, let me look at the polygon distribution more carefully
# to identify natural boundaries between prefectures

# For Harujima East (main body), let me divide into quadrants
print("=== HARUJIMA EAST SUB-REGIONS ===")
for name, xm, xM, ym, yM in [
    ("Far North (y<150)", 450, 2000, 0, 150),
    ("North (y 150-300)", 450, 2000, 150, 300),
    ("Central (y 300-450)", 450, 2000, 300, 450),
    ("South (y 450-600)", 450, 2000, 450, 600),
]:
    c = compute_centroid(h_east, xm, xM, ym, yM)
    if c:
        lx, ly = svg_to_label(c[0], c[1])
        print(f"  {name}: SVG({c[0]:.0f},{c[1]:.0f}) -> label({lx},{ly})")

print("\n=== HARUJIMA WEST SUB-REGIONS ===")
for name, xm, xM, ym, yM in [
    ("North (y<500)", 0, 450, 0, 500),
    ("South (y>500)", 0, 450, 500, 700),
]:
    c = compute_centroid(h_west, xm, xM, ym, yM)
    if c:
        lx, ly = svg_to_label(c[0], c[1])
        print(f"  {name}: SVG({c[0]:.0f},{c[1]:.0f}) -> label({lx},{ly})")

print("\n=== ISHIJIMA WEST SUB-REGIONS ===")
for name, xm, xM, ym, yM in [
    ("North (y<750)", 0, 500, 600, 750),
    ("Central (y 750-850)", 0, 500, 750, 850),
    ("South (y>850)", 0, 500, 850, 1100),
]:
    c = compute_centroid(i_west, xm, xM, ym, yM)
    if c:
        lx, ly = svg_to_label(c[0], c[1])
        print(f"  {name}: SVG({c[0]:.0f},{c[1]:.0f}) -> label({lx},{ly})")

print("\n=== ISHIJIMA EAST SUB-REGIONS ===")
for name, xm, xM, ym, yM in [
    ("North (y<750)", 500, 2000, 600, 750),
    ("Central (y 750-900)", 500, 2000, 750, 900),
    ("South (y>900)", 500, 2000, 900, 1100),
]:
    c = compute_centroid(i_east, xm, xM, ym, yM)
    if c:
        lx, ly = svg_to_label(c[0], c[1])
        print(f"  {name}: SVG({c[0]:.0f},{c[1]:.0f}) -> label({lx},{ly})")

print("\n=== YAGIKOSHU WEST SUB-REGIONS ===")
for name, xm, xM, ym, yM in [
    ("North (y<1300)", 0, 1400, 1100, 1300),
    ("Central (y 1300-1500)", 0, 1400, 1300, 1500),
    ("South (y>1500)", 0, 1400, 1500, 2000),
]:
    c = compute_centroid(y_west, xm, xM, ym, yM)
    if c:
        lx, ly = svg_to_label(c[0], c[1])
        print(f"  {name}: SVG({c[0]:.0f},{c[1]:.0f}) -> label({lx},{ly})")

print("\n=== YAGIKOSHU EAST SUB-REGIONS ===")
for name, xm, xM, ym, yM in [
    ("North (y<1500)", 1400, 2000, 1100, 1500),
    ("South (y>1500)", 1400, 2000, 1500, 2000),
]:
    c = compute_centroid(y_east, xm, xM, ym, yM)
    if c:
        lx, ly = svg_to_label(c[0], c[1])
        print(f"  {name}: SVG({c[0]:.0f},{c[1]:.0f}) -> label({lx},{ly})")

# Now let me also look at the GIS CSV files to get actual prefecture boundaries
# I'll try to read them from the Letta virtual filesystem
print("\n\n=== TRYING TO READ GIS FILES ===")
# The GIS files are in the virtual filesystem at GIS Folder/OK-XX.csv
# Let me try to read them from the current working directory
cwd = os.getcwd()
print(f"Current directory: {cwd}")

# Search for CSV files
for root, dirs, files in os.walk(r'B:\02_GIT CONNECTED'):
    csv_files = [f for f in files if f.endswith('.csv') and f.startswith('OK-')]
    if csv_files:
        print(f"Found {len(csv_files)} CSV files in {root}")
        for f in sorted(csv_files)[:5]:
            print(f"  {f}")
        break
