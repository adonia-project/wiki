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

def svg_to_label(svg_x, svg_y):
    """Convert SVG coordinates to Image label x/y values"""
    img_x = svg_x * SCALE + 6
    img_y = svg_y * SCALE + 8
    return (-round(img_x), -round(img_y))

def compute_centroid(polys, x_min=None, x_max=None, y_min=None, y_max=None):
    """Compute area-weighted centroid of polygons within a bounding box"""
    filtered = polys[:]
    if x_min is not None:
        filtered = [p for p in filtered if p['cx'] >= x_min]
    if x_max is not None:
        filtered = [p for p in filtered if p['cx'] < x_max]
    if y_min is not None:
        filtered = [p for p in filtered if p['cy'] >= y_min]
    if y_max is not None:
        filtered = [p for p in filtered if p['cy'] < y_max]
    if not filtered:
        return None
    total_area = sum(p['area'] for p in filtered)
    cx = sum(p['cx'] * p['area'] for p in filtered) / total_area
    cy = sum(p['cy'] * p['area'] for p in filtered) / total_area
    return (cx, cy)

# Island data
harujima = [p for p in poly_data if p['cy'] < 600]
ishijima = [p for p in poly_data if 600 <= p['cy'] < 1100]
yagikoshu = [p for p in poly_data if p['cy'] >= 1100]

# Manually assigned positions based on careful analysis of the SVG polygon distribution
# and the geography reference data.
#
# Key layout understanding:
# - The SVG shows a Y-shaped archipelago
# - Yagikoshu (south, SVG y > 1100) is the stem
# - Harujima (northwest, SVG y < 600) is the left branch
# - Ishijima (central, SVG y 600-1100) is the right branch
#
# Within each island, prefectures are distributed based on their sub-regions.
# I've computed centroids from the SVG polygon clusters for each sub-region
# and then manually adjusted individual prefecture positions to avoid overlaps.

positions = {}

# === HARUJIMA (SVG y < 600) ===
# Urakawa region (far north of eastern landmass)
positions['Iwate'] = svg_to_label(637, 160)       # Far NW (moved 25px down)
positions['Miyagi'] = svg_to_label(848, 173)       # Far NE (moved 5px down)

# Okami region (central Harujima)
positions['Akita'] = svg_to_label(756, 288)        # North-central (moved 15px down)
positions['Yamagata'] = svg_to_label(854, 185)     # North-central
positions['Fukushima'] = svg_to_label(1100, 347)   # East (moved ~20px down)
positions['Okami'] = svg_to_label(848, 367)        # Central (capital)
positions['Yonezawa'] = svg_to_label(635, 331)     # Central-west
positions['Tokuyama'] = svg_to_label(859, 512)     # South-central
positions['Okazaki'] = svg_to_label(1100, 547)     # South-east (moved ~20px down)

# Minami Harujima (western landmass)
positions['Hirogawa'] = svg_to_label(190, 528)     # Western north (moved ~20px down)
positions['Kofu'] = svg_to_label(280, 592)        # Western south
positions['Ishiwara'] = svg_to_label(148, 528)     # Western central

# === ISHIJIMA (SVG y 600-1100) ===
# Asuka region (eastern Ishijima)
positions['Aizawa'] = svg_to_label(853, 673)      # NE corner
positions['Noto'] = svg_to_label(865, 730)         # East, slightly south
positions['Gunma'] = svg_to_label(643, 807)       # Central-east
positions['Tochigi'] = svg_to_label(896, 807)      # East
positions['Shiga'] = svg_to_label(553, 774)        # Central
positions['Ishijima'] = svg_to_label(750, 855)    # Central-east

# Oku region (western Ishijima)
positions['Shimabara'] = svg_to_label(224, 650)    # NW corner
positions['Ehime'] = svg_to_label(411, 774)       # West-central
positions['Haruno'] = svg_to_label(485, 852)      # West-south

# Suzuka region (southern Ishijima)
positions['Tachibara'] = svg_to_label(566, 909)    # South-west
positions['Kiso'] = svg_to_label(596, 913)         # South-central
positions['Suzuka'] = svg_to_label(934, 1002)      # SE corner

# Ogasawara (separate island)
positions['Ogasawara'] = svg_to_label(974, 1021)   # Far SE

# === YAGIKOSHU (SVG y > 1100) ===
# Nankai region (northern Yagikoshu)
positions['Oita'] = svg_to_label(1041, 1173)       # Far NW
positions['Mutsu'] = svg_to_label(1089, 1161)      # NW
positions['Kii'] = svg_to_label(1223, 1182)        # North-central
positions['Aomori'] = svg_to_label(1240, 1192)     # North-central
positions['Mizuno'] = svg_to_label(1100, 1347)    # NW (moved ~20px down)
positions['Uruwa'] = svg_to_label(1200, 1300)      # North (adjusted)

# Kihoku region
positions['Sakai'] = svg_to_label(1379, 1409)      # Central (moved ~20px down)
positions['Kagami'] = svg_to_label(1150, 1350)    # West (adjusted)
positions['Nagayama'] = svg_to_label(1388, 1319)   # North-central
positions['Nagato'] = svg_to_label(1300, 1447)     # Central-west (moved ~20px down)
positions['Obama'] = svg_to_label(1450, 1447)      # Central-east (moved ~20px down)

# Miseto region
positions['Mie'] = svg_to_label(1374, 1425)        # Central
positions['Kurosaki'] = svg_to_label(1300, 1450)   # West (adjusted)
positions['Mito'] = svg_to_label(1374, 1440)       # Central
positions['Seto'] = svg_to_label(1495, 1441)       # East
positions['Toyozawa'] = svg_to_label(1495, 1480)   # East (adjusted south)
positions['Ise'] = svg_to_label(1530, 1449)        # Far east

# Mutsu region
positions['Tosa'] = svg_to_label(1371, 1678)       # South-central (moved ~20px down)
positions['Shiogami'] = svg_to_label(1582, 1645)    # South-east
positions['Naruto'] = svg_to_label(1639, 1469)     # East
positions['Okayama'] = svg_to_label(1688, 1551)    # Far east (moved 35px down)

# Nishi-Yagikoshu region
positions['Kochi'] = svg_to_label(1838, 1528)      # Far east (moved ~25px down)
positions['Saitama'] = svg_to_label(1750, 1559)    # Far east (moved ~25px down)

# Now generate the template
template_order = [
    "Aomori", "Oita", "Kii", "Sakai", "Mutsu", "Uruwa", "Mizuno", "Nagato",
    "Kagami", "Obama", "Nagayama", "Ise", "Mito", "Kurosaki", "Seto",
    "Toyozawa", "Mie", "Saitama", "Kochi", "Okayama", "Shiogami", "Tosa",
    "Naruto", "Suzuka", "Hirogawa", "Ishiwara", "Kofu", "Okazaki",
    "Fukushima", "Tokuyama", "Yonezawa", "Okami", "Tachibara", "Akita",
    "Miyagi", "Yamagata", "Kiso", "Shimabara", "Haruno", "Iwate", "Ehime",
    "Tochigi", "Shiga", "Noto", "Ishijima", "Gunma", "Aizawa", "Ogasawara"
]

display_names = {
    "Okami": "OMA", "Toyozawa": "TMA",
}

print("=== CORRECTED TEMPLATE ===")
print()
for name in template_order:
    if name in positions and positions[name]:
        x, y = positions[name]
        display = display_names.get(name, name)
        if name in ["Okami", "Toyozawa"]:
            flagicon = f"{name} Metropolis"
            link = f"{name} Metropolis"
        else:
            flagicon = f"{name} Prefecture"
            link = f"{name} Prefecture"
        line = "{{Image label|x=" + str(x) + "|y=" + str(y) + "|scale={{{width|-1}}}|text= {{small|{{flagicon|" + flagicon + "}}<br>'''[[" + link + "|" + display + "]]'''}}}}"
        print(line)
    else:
        print(f"!!! {name}: POSITION NOT FOUND !!!")

# Comparison table
print("\n\n=== COMPARISON TABLE ===")
print(f"{'Prefecture':>15} {'Old X':>6} {'Old Y':>6} {'New X':>6} {'New Y':>6} {'Shift':>12}")

old_labels = {
    "Aomori": (-669, -685), "Oita": (-767, -605), "Kii": (-619, -594),
    "Sakai": (-508, -592), "Mutsu": (-571, -584), "Uruwa": (-572, -528),
    "Mizuno": (-536, -526), "Nagato": (-501, -509), "Kagami": (-535, -502),
    "Obama": (-444, -481), "Nagayama": (-454, -456), "Ise": (-400, -445),
    "Mito": (-403, -432), "Kurosaki": (-439, -428), "Seto": (-410, -398),
    "Toyozawa": (-395, -416), "Mie": (-356, -415), "Saitama": (-292, -383),
    "Kochi": (-259, -382), "Okayama": (-218, -369), "Shiogami": (-299, -358),
    "Tosa": (-183, -353), "Naruto": (-196, -339), "Suzuka": (-360, -316),
    "Hirogawa": (-166, -312), "Ishiwara": (-198, -298), "Kofu": (-155, -284),
    "Okazaki": (-116, -271), "Fukushima": (-76, -263), "Tokuyama": (-125, -261),
    "Yonezawa": (-89, -248), "Okami": (-103, -243), "Tachibara": (-331, -235),
    "Akita": (-66, -233), "Miyagi": (-23, -233), "Yamagata": (-97, -232),
    "Kiso": (-361, -227), "Shimabara": (-332, -213), "Haruno": (-360, -189),
    "Iwate": (-58, -185), "Ehime": (-325, -184), "Tochigi": (-341, -161),
    "Shiga": (-325, -159), "Noto": (-357, -157), "Ishijima": (-346, -139),
    "Gunma": (-319, -136), "Aizawa": (-312, -118), "Ogasawara": (-246, -32),
}

for name in template_order:
    if name in positions and positions[name] and name in old_labels:
        ox, oy = old_labels[name]
        nx, ny = positions[name]
        dx = nx - ox
        dy = ny - oy
        print(f"{name:>15} {ox:>6} {oy:>6} {nx:>6} {ny:>6} ({dx:+d},{dy:+d})")
