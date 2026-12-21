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

# Now compute positions for each prefecture
# I'll use the SVG polygon distribution to estimate positions
# and manually adjust based on the geography reference

# The key layout:
# HARUJIMA (north, SVG y < 600): Two landmasses
#   - Western (x 31-332, y 407-615): Small peninsula
#   - Eastern (x 529-1381, y 9-618): Main body
# ISHIJIMA (central, SVG y 600-1100): Two landmasses
#   - Western (x 153-532, y 574-940)
#   - Eastern (x 441-1157, y 561-1145)
# YAGIKOSHU (south, SVG y > 1100): Two landmasses
#   - Western (x 877-1485, y 1077-1701)
#   - Eastern (x 1409-1914, y 1368-1756)

# Prefecture positions (manually assigned based on sub-region analysis)
# Format: (name, display_name, flagicon_name, x, y)

positions = {}

# === HARUJIMA (SVG y < 600) ===

# Urakawa region (northern Harujima)
c = compute_centroid(harujima, 600, 800, 0, 200)
positions['Iwate'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(harujima, 800, 1100, 0, 200)
positions['Miyagi'] = svg_to_label(c[0], c[1]) if c else None

# Okami region (central Harujima)
c = compute_centroid(harujima, 700, 900, 200, 350)
positions['Akita'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(harujima, 800, 1000, 200, 350)
positions['Yamagata'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(harujima, 1000, 1400, 200, 400)
positions['Fukushima'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(harujima, 700, 900, 350, 450)
positions['Okami'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(harujima, 600, 800, 300, 450)
positions['Yonezawa'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(harujima, 800, 1000, 450, 600)
positions['Tokuyama'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(harujima, 1100, 1400, 350, 550)
positions['Okazaki'] = svg_to_label(c[0], c[1]) if c else None

# Minami Harujima (western landmass)
c = compute_centroid(harujima, 100, 250, 400, 550)
positions['Hirogawa'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(harujima, 200, 350, 500, 620)
positions['Kofu'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(harujima, 0, 200, 450, 600)
positions['Ishiwara'] = svg_to_label(c[0], c[1]) if c else None

# === ISHIJIMA (SVG y 600-1100) ===

# Asuka region (eastern Ishijima)
c = compute_centroid(ishijima, 700, 900, 600, 750)
positions['Aizawa'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(ishijima, 800, 1000, 600, 750)
positions['Noto'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(ishijima, 600, 800, 700, 850)
positions['Gunma'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(ishijima, 800, 1000, 700, 850)
positions['Tochigi'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(ishijima, 500, 700, 700, 850)
positions['Shiga'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(ishijima, 700, 900, 750, 900)
positions['Ishijima'] = svg_to_label(c[0], c[1]) if c else None

# Oku region (western Ishijima)
c = compute_centroid(ishijima, 0, 300, 600, 750)
positions['Shimabara'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(ishijima, 200, 450, 700, 850)
positions['Ehime'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(ishijima, 300, 550, 800, 950)
positions['Haruno'] = svg_to_label(c[0], c[1]) if c else None

# Suzuka region (southern Ishijima)
c = compute_centroid(ishijima, 400, 600, 850, 1000)
positions['Tachibara'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(ishijima, 500, 700, 850, 1000)
positions['Kiso'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(ishijima, 700, 1000, 900, 1100)
positions['Suzuka'] = svg_to_label(c[0], c[1]) if c else None

# Ogasawara (separate island)
c = compute_centroid(ishijima, 900, 1200, 900, 1100)
positions['Ogasawara'] = svg_to_label(c[0], c[1]) if c else None

# === YAGIKOSHU (SVG y > 1100) ===

# Nankai region (northern Yagikoshu)
c = compute_centroid(yagikoshu, 877, 1050, 1100, 1250)
positions['Oita'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(yagikoshu, 1000, 1200, 1100, 1250)
positions['Mutsu'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(yagikoshu, 1100, 1300, 1100, 1250)
positions['Kii'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(yagikoshu, 1200, 1400, 1100, 1300)
positions['Aomori'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(yagikoshu, 1000, 1200, 1250, 1400)
positions['Mizuno'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(yagikoshu, 1100, 1300, 1250, 1400)
positions['Uruwa'] = svg_to_label(c[0], c[1]) if c else None

# Kihoku region
c = compute_centroid(yagikoshu, 1200, 1400, 1250, 1400)
positions['Sakai'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(yagikoshu, 1300, 1500, 1100, 1350)
positions['Nagayama'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(yagikoshu, 1100, 1300, 1300, 1450)
positions['Kagami'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(yagikoshu, 1200, 1400, 1300, 1450)
positions['Nagato'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(yagikoshu, 1300, 1500, 1300, 1450)
positions['Obama'] = svg_to_label(c[0], c[1]) if c else None

# Miseto region
c = compute_centroid(yagikoshu, 1300, 1500, 1350, 1500)
positions['Mie'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(yagikoshu, 1200, 1400, 1400, 1550)
positions['Kurosaki'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(yagikoshu, 1300, 1500, 1400, 1550)
positions['Mito'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(yagikoshu, 1400, 1600, 1350, 1500)
positions['Seto'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(yagikoshu, 1400, 1600, 1400, 1550)
positions['Toyozawa'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(yagikoshu, 1500, 1700, 1350, 1500)
positions['Ise'] = svg_to_label(c[0], c[1]) if c else None

# Mutsu region
c = compute_centroid(yagikoshu, 1300, 1500, 1500, 1650)
positions['Tosa'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(yagikoshu, 1400, 1600, 1500, 1650)
positions['Shiogami'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(yagikoshu, 1500, 1700, 1450, 1600)
positions['Naruto'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(yagikoshu, 1600, 1800, 1400, 1550)
positions['Okayama'] = svg_to_label(c[0], c[1]) if c else None

# Nishi-Yagikoshu region
c = compute_centroid(yagikoshu, 1700, 2000, 1400, 1600)
positions['Kochi'] = svg_to_label(c[0], c[1]) if c else None

c = compute_centroid(yagikoshu, 1600, 1900, 1450, 1650)
positions['Saitama'] = svg_to_label(c[0], c[1]) if c else None

# Now print the results in template format
print("=== CORRECTED TEMPLATE ===")
print()

# Order: same as the original template (top to bottom of the map, which is
# south to north in SVG coordinates since y increases downward)
# So we go: Yagikoshu (south, high y) first, then Ishijima, then Harujima (north, low y)

# Sort by SVG y-coordinate (which is -y in label coords, so sort by |y| descending)
sorted_positions = sorted(positions.items(), key=lambda x: abs(x[1][1]) if x[1] else 0, reverse=True)

# Template labels in the original order
template_order = [
    "Aomori", "Oita", "Kii", "Sakai", "Mutsu", "Uruwa", "Mizuno", "Nagato",
    "Kagami", "Obama", "Nagayama", "Ise", "Mito", "Kurosaki", "Seto",
    "Toyozawa", "Mie", "Saitama", "Kochi", "Okayama", "Shiogami", "Tosa",
    "Naruto", "Suzuka", "Hirogawa", "Ishiwara", "Kofu", "Okazaki",
    "Fukushima", "Tokuyama", "Yonezawa", "Okami", "Tachibara", "Akita",
    "Miyagi", "Yamagata", "Kiso", "Shimabara", "Haruno", "Iwate", "Ehime",
    "Tochigi", "Shiga", "Noto", "Ishijima", "Gunma", "Aizawa", "Ogasawara"
]

# Display names
display_names = {
    "Okami": "OMA", "Toyozawa": "TMA", "Aomori": "Aomori",
}

# Print each label line
for name in template_order:
    if name in positions and positions[name]:
        x, y = positions[name]
        display = display_names.get(name, name)
        flagicon = f"{name} Prefecture" if name not in ["Okami", "Toyozawa"] else f"{name} Metropolis"
        link = f"{name} Prefecture" if name not in ["Okami", "Toyozawa"] else f"{name} Metropolis"
        line = "{{Image label|x=" + str(x) + "|y=" + str(y) + "|scale={{{width|-1}}}|text= {{small|{{flagicon|" + flagicon + "}}<br>'''[[" + link + "|" + display + "]]'''}}}}"
        print(line)
    else:
        print(f"!!! {name}: POSITION NOT FOUND !!!")

# Also print a comparison table
print("\n\n=== COMPARISON TABLE ===")
print(f"{'Prefecture':>15} {'Old X':>6} {'Old Y':>6} {'New X':>6} {'New Y':>6} {'Shift':>10}")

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
