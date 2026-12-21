import re
import math
import json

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

def svg_to_label(svg_x, svg_y):
    """Convert SVG coordinates to Image label x/y values"""
    img_x = svg_x * SCALE + 6
    img_y = svg_y * SCALE + 8
    return (-round(img_x), -round(img_y))

# Now I need to assign each prefecture to a position on the SVG.
# The key challenge is that the SVG has no labels, so I need to
# estimate positions based on the polygon distribution.

# Strategy: I'll divide each island into a grid and compute
# the centroid of each grid cell. Then I'll assign prefectures
# to grid cells based on their known sub-region.

# From the reference data, I know the sub-regions:
# HARUJIMA:
#   Okami region: Okami, Fukushima, Yamagata, Yonezawa, Tokuyama, Okazaki
#   Urakawa region: Miyagi, Iwate
#   Minami Harujima: Hirogawa, Kofu, Ishiwara

# ISHIJIMA:
#   Asuka region: Gunma, Shiga, Ishijima, Tochigi, Aizawa, Noto
#   Oku region: Shimabara, Ehime, Haruno
#   Suzuka region: Tachibara, Kiso, Suzuka
#   Ogasawara: Ogasawara

# YAGIKOSHU:
#   Nankai: Mutsu, Kii, Aomori, Oita, Mizuno, Uruwa, Sakai
#   Kihoku: Nagayama, Kagami, Nagato, Obama
#   Miseto: Mie, Kurosaki, Mito, Seto, Toyozawa, Ise
#   Mutsu: Tosa, Shiogami, Naruto, Okayama
#   Nishi-Yagikoshu: Kochi, Saitama

# Now I need to figure out the spatial layout within each island.
# Let me use the polygon distribution to estimate positions.

# For each island, I'll create a grid of cells and compute centroids.
# Then I'll assign prefectures to cells based on their sub-region.

# HARUJIMA (SVG y < 600)
# The island has two landmasses:
#   Western (x 31-332): Small peninsula/tail
#   Eastern (x 529-1381): Main body

# From the polygon analysis:
# Western Harujima centroid: (260, 579)
# Eastern Harujima has these sub-regions:
#   Far North (y<150): (721, 95) - small islands
#   North (y 150-300): (799, 223) - Iwate, Miyagi area
#   Central (y 300-450): (860, 368) - Okami, Fukushima, Yamagata area
#   South (y 450-600): (981, 514) - Okazaki, connecting area

# Let me assign prefectures based on this:
# Urakawa (Miyagi, Iwate) -> Far North + North
# Okami region (Okami, Fukushima, Yamagata, Yonezawa, Tokuyama, Okazaki) -> Central + South
# Minami Harujima (Hirogawa, Kofu, Ishiwara) -> Western landmass

# But wait - the western landmass is small (31 polygons) and the Minami Harujima
# region has 3 prefectures. Let me reconsider.

# Actually, looking at the SVG more carefully:
# The western landmass (x 31-332, y 407-615) is at the BOTTOM of Harujima
# This is likely the "tail" that connects to Ishijima
# The Minami Harujima prefectures (Hirogawa, Kofu, Ishiwara) are probably
# in the southern part of the eastern landmass

# Let me re-examine the eastern Harujima more carefully
h_east = [p for p in poly_data if p['cy'] < 600 and p['cx'] >= 450]

# Divide into finer grid cells
print("=== HARUJIMA EAST - FINE GRID ===")
grid_cells = []
for y_min, y_max in [(0, 150), (150, 250), (250, 350), (350, 450), (450, 550), (550, 650)]:
    for x_min, x_max in [(450, 700), (700, 900), (900, 1100), (1100, 2000)]:
        cell_polys = [p for p in h_east if x_min <= p['cx'] < x_max and y_min <= p['cy'] < y_max]
        if cell_polys:
            total_area = sum(p['area'] for p in cell_polys)
            cx = sum(p['cx'] * p['area'] for p in cell_polys) / total_area
            cy = sum(p['cy'] * p['area'] for p in cell_polys) / total_area
            lx, ly = svg_to_label(cx, cy)
            print(f"  x[{x_min}-{x_max}] y[{y_min}-{y_max}]: {len(cell_polys)} polys, SVG({cx:.0f},{cy:.0f}) -> label({lx},{ly})")
            grid_cells.append((cx, cy, len(cell_polys)))

# Now let me look at the western Harujima
h_west = [p for p in poly_data if p['cy'] < 600 and p['cx'] < 450]
print("\n=== HARUJIMA WEST - FINE GRID ===")
for y_min, y_max in [(0, 450), (450, 550), (550, 650)]:
    for x_min, x_max in [(0, 150), (150, 250), (250, 450)]:
        cell_polys = [p for p in h_west if x_min <= p['cx'] < x_max and y_min <= p['cy'] < y_max]
        if cell_polys:
            total_area = sum(p['area'] for p in cell_polys)
            cx = sum(p['cx'] * p['area'] for p in cell_polys) / total_area
            cy = sum(p['cy'] * p['area'] for p in cell_polys) / total_area
            lx, ly = svg_to_label(cx, cy)
            print(f"  x[{x_min}-{x_max}] y[{y_min}-{y_max}]: {len(cell_polys)} polys, SVG({cx:.0f},{cy:.0f}) -> label({lx},{ly})")

# ISHIJIMA
ishijima = [p for p in poly_data if 600 <= p['cy'] < 1100]
print("\n=== ISHIJIMA - FINE GRID ===")
for y_min, y_max in [(600, 700), (700, 800), (800, 900), (900, 1000), (1000, 1100)]:
    for x_min, x_max in [(0, 300), (300, 500), (500, 700), (700, 900), (900, 1200)]:
        cell_polys = [p for p in ishijima if x_min <= p['cx'] < x_max and y_min <= p['cy'] < y_max]
        if cell_polys:
            total_area = sum(p['area'] for p in cell_polys)
            cx = sum(p['cx'] * p['area'] for p in cell_polys) / total_area
            cy = sum(p['cy'] * p['area'] for p in cell_polys) / total_area
            lx, ly = svg_to_label(cx, cy)
            print(f"  x[{x_min}-{x_max}] y[{y_min}-{y_max}]: {len(cell_polys)} polys, SVG({cx:.0f},{cy:.0f}) -> label({lx},{ly})")

# YAGIKOSHU
yagikoshu = [p for p in poly_data if p['cy'] >= 1100]
print("\n=== YAGIKOSHU - FINE GRID ===")
for y_min, y_max in [(1100, 1250), (1250, 1400), (1400, 1550), (1550, 1800)]:
    for x_min, x_max in [(800, 1100), (1100, 1300), (1300, 1500), (1500, 1700), (1700, 2000)]:
        cell_polys = [p for p in yagikoshu if x_min <= p['cx'] < x_max and y_min <= p['cy'] < y_max]
        if cell_polys:
            total_area = sum(p['area'] for p in cell_polys)
            cx = sum(p['cx'] * p['area'] for p in cell_polys) / total_area
            cy = sum(p['cy'] * p['area'] for p in cell_polys) / total_area
            lx, ly = svg_to_label(cx, cy)
            print(f"  x[{x_min}-{x_max}] y[{y_min}-{y_max}]: {len(cell_polys)} polys, SVG({cx:.0f},{cy:.0f}) -> label({lx},{ly})")
