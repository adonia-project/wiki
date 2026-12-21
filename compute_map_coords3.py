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

# The SVG has 3 main islands. Let me identify the major landmass clusters
# more carefully by looking at the polygon distribution

# Harujima (north): y < 600
# Two main landmasses:
#   - Western (x 31-332, y 407-615) - this is the "tail" of Harujima
#   - Eastern (x 529-1381, y 9-618) - this is the main Harujima body

# Ishijima (central): y 600-1100
# Two main landmasses:
#   - Western (x 153-532, y 574-940) - western Ishijima
#   - Eastern (x 441-1157, y 561-1145) - eastern Ishijima

# Yagikoshu (south): y >= 1100
# Two main landmasses:
#   - Western (x 877-1485, y 1077-1701) - main Yagikoshu
#   - Eastern (x 1409-1914, y 1368-1756) - eastern Yagikoshu

# Now I need to figure out where each prefecture is on the map.
# Since the SVG has no labels, I need to use the GIS data.
# Let me try to read the GIS CSV files from the virtual filesystem path

# Actually, the GIS files are in the Letta virtual filesystem, not on disk.
# Let me try a different approach - I'll use the known prefecture positions
# from the reference data and the SVG structure to estimate positions.

# Key observations:
# 1. Harujima is the northern island with the capital Okami
# 2. Ishijima is the central industrial island
# 3. Yagikoshu is the southern subtropical island

# The SVG shows:
# Harujima: Two landmasses - a small western one and a large eastern one
# Ishijima: Two landmasses - western and eastern
# Yagikoshu: Two landmasses - western and eastern

# Let me now try to identify prefecture positions by looking at the
# polygon clusters more carefully

# For Harujima, the eastern landmass has these sub-regions:
# - North tip (y < 200): Small islands/peninsulas
# - Upper (y 200-400): Northern Harujima
# - Middle (y 400-500): Central Harujima (includes Okami area)
# - Lower (y 500-600): Southern Harujima

# Let me compute the centroid of each sub-region more precisely
# by dividing the Harujima eastern landmass into a grid

harujima_east = [p for p in poly_data if p['cy'] < 600 and p['cx'] >= 450]
harujima_west = [p for p in poly_data if p['cy'] < 600 and p['cx'] < 450]

ishijima_east = [p for p in poly_data if 600 <= p['cy'] < 1100 and p['cx'] >= 500]
ishijima_west = [p for p in poly_data if 600 <= p['cy'] < 1100 and p['cx'] < 500]

yagikoshu_west = [p for p in poly_data if p['cy'] >= 1100 and p['cx'] < 1400]
yagikoshu_east = [p for p in poly_data if p['cy'] >= 1100 and p['cx'] >= 1400]

# Now let me compute more detailed sub-regions for each island
# I'll divide each island into a grid and compute centroids

def compute_region_centroid(polys, x_min, x_max, y_min, y_max):
    """Compute the area-weighted centroid of polygons within a bounding box"""
    filtered = [p for p in polys if x_min <= p['cx'] <= x_max and y_min <= p['cy'] <= y_max]
    if not filtered:
        return None
    total_area = sum(p['area'] for p in filtered)
    cx = sum(p['cx'] * p['area'] for p in filtered) / total_area
    cy = sum(p['cy'] * p['area'] for p in filtered) / total_area
    return (cx, cy, len(filtered))

# Harujima sub-regions
print("=== HARUJIMA SUB-REGIONS ===")
# The eastern landmass spans x=529-1381, y=9-618
# Let's divide it into quadrants
h_regions = [
    ("NE Harujima (y<300, x>800)", harujima_east, 800, 2000, 0, 300),
    ("NC Harujima (y<300, x<800)", harujima_east, 450, 800, 0, 300),
    ("SE Harujima (y>300, x>800)", harujima_east, 800, 2000, 300, 600),
    ("SC Harujima (y>300, x<800)", harujima_east, 450, 800, 300, 600),
    ("SW Harujima", harujima_west, 0, 450, 0, 600),
]

for name, polys, x_min, x_max, y_min, y_max in h_regions:
    result = compute_region_centroid(polys, x_min, x_max, y_min, y_max)
    if result:
        cx, cy, n = result
        # Convert to Image label coordinates
        img_x = cx * SCALE + 6
        img_y = cy * SCALE + 8
        label_x = -round(img_x)
        label_y = -round(img_y)
        print(f"  {name}: SVG({cx:.0f},{cy:.0f}) -> Img({img_x:.0f},{img_y:.0f}) -> label({label_x},{label_y}) [{n} polys]")

# Ishijima sub-regions
print("\n=== ISHIJIMA SUB-REGIONS ===")
i_regions = [
    ("NW Ishijima (y<800, x<400)", ishijima_west + ishijima_east, 0, 400, 600, 800),
    ("NC Ishijima (y<800, x>400)", ishijima_west + ishijima_east, 400, 800, 600, 800),
    ("NE Ishijima (y<800, x>800)", ishijima_west + ishijima_east, 800, 2000, 600, 800),
    ("SW Ishijima (y>800, x<400)", ishijima_west + ishijima_east, 0, 400, 800, 1100),
    ("SC Ishijima (y>800, x 400-800)", ishijima_west + ishijima_east, 400, 800, 800, 1100),
    ("SE Ishijima (y>800, x>800)", ishijima_west + ishijima_east, 800, 2000, 800, 1100),
]

for name, polys, x_min, x_max, y_min, y_max in i_regions:
    result = compute_region_centroid(polys, x_min, x_max, y_min, y_max)
    if result:
        cx, cy, n = result
        img_x = cx * SCALE + 6
        img_y = cy * SCALE + 8
        label_x = -round(img_x)
        label_y = -round(img_y)
        print(f"  {name}: SVG({cx:.0f},{cy:.0f}) -> Img({img_x:.0f},{img_y:.0f}) -> label({label_x},{label_y}) [{n} polys]")

# Yagikoshu sub-regions
print("\n=== YAGIKOSHU SUB-REGIONS ===")
y_regions = [
    ("NW Yagikoshu (y<1400, x<1400)", yagikoshu_west + yagikoshu_east, 0, 1400, 1100, 1400),
    ("NE Yagikoshu (y<1400, x>1400)", yagikoshu_west + yagikoshu_east, 1400, 2000, 1100, 1400),
    ("SW Yagikoshu (y>1400, x<1400)", yagikoshu_west + yagikoshu_east, 0, 1400, 1400, 2000),
    ("SE Yagikoshu (y>1400, x>1400)", yagikoshu_west + yagikoshu_east, 1400, 2000, 1400, 2000),
]

for name, polys, x_min, x_max, y_min, y_max in y_regions:
    result = compute_region_centroid(polys, x_min, x_max, y_min, y_max)
    if result:
        cx, cy, n = result
        img_x = cx * SCALE + 6
        img_y = cy * SCALE + 8
        label_x = -round(img_x)
        label_y = -round(img_y)
        print(f"  {name}: SVG({cx:.0f},{cy:.0f}) -> Img({img_x:.0f},{img_y:.0f}) -> label({label_x},{label_y}) [{n} polys]")

# Now let me try to map each prefecture to its approximate position
# based on the geography reference data

# The key mapping from the reference:
# HARUJIMA (north, SVG y < 600):
#   Okami region: Okami (OK-01), Fukushima (OK-04), Yamagata (OK-11), Yonezawa (OK-12), Tokuyama (OK-10), Okazaki (OK-09)
#   Urakawa region: Miyagi (OK-02), Iwate (OK-07)
#   Minami Harujima: Hirogawa (OK-05), Kofu (OK-08), Ishiwara (OK-06)

# ISHIJIMA (central, SVG y 600-1100):
#   Asuka region: Gunma (OK-15), Shiga (OK-21), Ishijima (OK-17), Tochigi (OK-24), Aizawa (OK-13), Noto (OK-19)
#   Oku region: Shimabara (OK-22), Ehime (OK-14), Haruno (OK-16)
#   Suzuka region: Tachibara (OK-23), Kiso (OK-18), Suzuka (OK-32)
#   Ogasawara: Ogasawara (OK-20)

# YAGIKOSHU (south, SVG y > 1100):
#   Nankai: Mutsu (OK-45), Kii (OK-48), Aomori (OK-46), Oita (OK-47), Mizuno (OK-43), Uruwa (OK-44), Sakai (OK-42)
#   Kihoku: Nagayama (OK-36), Kagami (OK-41), Nagato (OK-39), Obama (OK-40)
#   Miseto: Mie (OK-34), Kurosaki (OK-35), Mito (OK-26), Seto (OK-27), Toyozawa (OK-25), Ise (OK-30)
#   Mutsu: Tosa (OK-33), Shiogami (OK-38), Naruto (OK-37), Okayama (OK-31)
#   Nishi-Yagikoshu: Kochi (OK-29), Saitama (OK-28)

# Now I need to figure out the spatial layout within each island.
# The GIS data would help, but since it's not accessible on disk,
# I'll use the SVG polygon clusters to estimate positions.

# Let me try a more detailed analysis of the SVG structure
# by looking at the polygon boundaries and gaps

# For Harujima, let me find the main "peninsula" shapes
print("\n\n=== DETAILED HARUJIMA ANALYSIS ===")
# Sort by area (largest first) to find the main landmasses
harujima_all = [p for p in poly_data if p['cy'] < 600]
harujima_all.sort(key=lambda p: p['area'], reverse=True)

# The largest polygon (idx 22, 13489 pts) is the main outline
# Let's look at the next largest polygons which are likely prefecture subdivisions
print("Harujima largest polygons:")
for p in harujima_all[:15]:
    print(f"  idx={p['idx']:3d}  cx={p['cx']:7.1f}  cy={p['cy']:7.1f}  area={p['area']:5d}  "
          f"bbox=({p['min_x']:.0f},{p['min_y']:.0f})-({p['max_x']:.0f},{p['max_y']:.0f})")

# For Ishijima
print("\n=== DETAILED ISHIJIMA ANALYSIS ===")
ishijima_all = [p for p in poly_data if 600 <= p['cy'] < 1100]
ishijima_all.sort(key=lambda p: p['area'], reverse=True)
print("Ishijima largest polygons:")
for p in ishijima_all[:15]:
    print(f"  idx={p['idx']:3d}  cx={p['cx']:7.1f}  cy={p['cy']:7.1f}  area={p['area']:5d}  "
          f"bbox=({p['min_x']:.0f},{p['min_y']:.0f})-({p['max_x']:.0f},{p['max_y']:.0f})")

# For Yagikoshu
print("\n=== DETAILED YAGIKOSHU ANALYSIS ===")
yagikoshu_all = [p for p in poly_data if p['cy'] >= 1100]
yagikoshu_all.sort(key=lambda p: p['area'], reverse=True)
print("Yagikoshu largest polygons:")
for p in yagikoshu_all[:15]:
    print(f"  idx={p['idx']:3d}  cx={p['cx']:7.1f}  cy={p['cy']:7.1f}  area={p['area']:5d}  "
          f"bbox=({p['min_x']:.0f},{p['min_y']:.0f})-({p['max_x']:.0f},{p['max_y']:.0f})")
