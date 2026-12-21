import re
import math
from collections import defaultdict

# Read the SVG
with open(r'B:\02_GIT CONNECTED\wiki\prefectures_wikipedia_style.svg', 'r', encoding='utf-8') as f:
    content = f.read()

# SVG dimensions
SVG_W = 2002.689
SVG_H = 1782.483
IMG_W = 850  # display width in pixels

# Parse all polygons
all_polys = re.findall(r'<polygon([^>]*)>', content)
print(f'Total polygons: {len(all_polys)}')

# Compute centroids and bounding boxes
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
        area = len(xs)  # proxy for area
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        poly_data.append({
            'idx': i,
            'cx': cx, 'cy': cy,
            'area': area,
            'min_x': min_x, 'max_x': max_x,
            'min_y': min_y, 'max_y': max_y,
            'width': max_x - min_x,
            'height': max_y - min_y
        })

# The SVG has 3 main islands. Let's identify them by their bounding boxes.
# Sort by area (largest first) to find the main landmasses
poly_data.sort(key=lambda x: x['area'], reverse=True)

# Print top 20 to understand the structure
print("\nTop 20 largest polygons:")
for p in poly_data[:20]:
    print(f"  idx={p['idx']:3d}  cx={p['cx']:7.1f}  cy={p['cy']:7.1f}  area={p['area']:5d}  "
          f"bbox=({p['min_x']:.0f},{p['min_y']:.0f})-({p['max_x']:.0f},{p['max_y']:.0f})  "
          f"size={p['width']:.0f}x{p['height']:.0f}")

# Now let's identify the 3 main islands by clustering
# Harujima (north): should be around y=0-600
# Ishijima (central): should be around y=600-1100
# Yagikoshu (south): should be around y=1100-1782

# Group polygons by island based on centroid y-coordinate
# But first, let's find the main landmass polygons (the big ones that form the island outlines)
# The largest polygon (idx 22, 13489 pts) is likely the main Harujima outline
# The second largest (idx 267, 11344 pts) is likely Ishijima
# The third (idx 158, 2500 pts) might be part of Yagikoshu

# Let's look at the overall bounding box of all polygons
all_min_x = min(p['min_x'] for p in poly_data)
all_max_x = max(p['max_x'] for p in poly_data)
all_min_y = min(p['min_y'] for p in poly_data)
all_max_y = max(p['max_y'] for p in poly_data)
print(f"\nOverall bounding box: ({all_min_x:.0f},{all_min_y:.0f})-({all_max_x:.0f},{all_max_y:.0f})")

# Group by rough y-position
islands = {'Harujima': [], 'Ishijima': [], 'Yagikoshu': [], 'Other': []}
for p in poly_data:
    if p['cy'] < 600:
        islands['Harujima'].append(p)
    elif p['cy'] < 1100:
        islands['Ishijima'].append(p)
    elif p['cy'] >= 1100:
        islands['Yagikoshu'].append(p)

for name, polys in islands.items():
    total_area = sum(p['area'] for p in polys)
    print(f"\n{name}: {len(polys)} polygons, total area proxy: {total_area}")
    # Show the bounding box of the island
    if polys:
        min_x = min(p['min_x'] for p in polys)
        max_x = max(p['max_x'] for p in polys)
        min_y = min(p['min_y'] for p in polys)
        max_y = max(p['max_y'] for p in polys)
        print(f"  Bounding box: ({min_x:.0f},{min_y:.0f})-({max_x:.0f},{max_y:.0f})")

# Now let's look at the prefecture data from the reference file
# and try to match SVG positions to prefectures
# The key is: we know which prefectures are on which island, and roughly where they are

# Prefecture data (from the CSV):
# Format: name, region, island, ISO
prefectures = [
    # Yagikoshu (south) - Nankai region
    ("Mutsu", "Nankai", "Yagikoshu", "OK-45"),
    ("Kii", "Nankai", "Yagikoshu", "OK-48"),
    ("Aomori", "Nankai", "Yagikoshu", "OK-46"),
    ("Oita", "Nankai", "Yagikoshu", "OK-47"),
    ("Mizuno", "Nankai", "Yagikoshu", "OK-43"),
    # Yagikoshu - Kihoku region
    ("Nagayama", "Kihoku", "Yagikoshu", "OK-36"),
    ("Kagami", "Kihoku", "Yagikoshu", "OK-41"),
    ("Nagato", "Kihoku", "Yagikoshu", "OK-39"),
    ("Obama", "Kihoku", "Yagikoshu", "OK-40"),
    ("Sakai", "Nankai", "Yagikoshu", "OK-42"),
    # Yagikoshu - Miseto region
    ("Mie", "Miseto", "Yagikoshu", "OK-34"),
    ("Kurosaki", "Miseto", "Yagikoshu", "OK-35"),
    ("Mito", "Miseto", "Yagikoshu", "OK-26"),
    ("Seto", "Miseto", "Yagikoshu", "OK-27"),
    ("Toyozawa", "Miseto", "Yagikoshu", "OK-25"),
    ("Ise", "Miseto", "Yagikoshu", "OK-30"),
    # Yagikoshu - Mutsu region
    ("Tosa", "Mutsu", "Yagikoshu", "OK-33"),
    ("Uruwa", "Nankai", "Yagikoshu", "OK-44"),
    ("Shiogami", "Mutsu", "Yagikoshu", "OK-38"),
    ("Naruto", "Mutsu", "Yagikoshu", "OK-37"),
    ("Okayama", "Mutsu", "Yagikoshu", "OK-31"),
    # Yagikoshu - Nishi-Yagikoshu region
    ("Kochi", "Nishi-Yagikoshu", "Yagikoshu", "OK-29"),
    ("Saitama", "Nishi-Yagikoshu", "Yagikoshu", "OK-28"),
    # Harujima (north)
    ("Okami", "Okami", "Harujima", "OK-01"),
    ("Fukushima", "Okami", "Harujima", "OK-04"),
    ("Yamagata", "Okami", "Harujima", "OK-11"),
    ("Akita", "Okami", "Harujima", "OK-03"),
    ("Yonezawa", "Okami", "Harujima", "OK-12"),
    ("Tokuyama", "Okami", "Harujima", "OK-10"),
    ("Miyagi", "Urakawa", "Harujima", "OK-02"),
    ("Iwate", "Urakawa", "Harujima", "OK-07"),
    ("Okazaki", "Okami", "Harujima", "OK-09"),
    ("Hirogawa", "Minami Harujima", "Harujima", "OK-05"),
    ("Kofu", "Minami Harujima", "Harujima", "OK-08"),
    ("Ishiwara", "Minami Harujima", "Harujima", "OK-06"),
    # Ishijima (central)
    ("Gunma", "Asuka", "Ishijima", "OK-15"),
    ("Shiga", "Asuka", "Ishijima", "OK-21"),
    ("Ishijima", "Asuka", "Ishijima", "OK-17"),
    ("Tochigi", "Asuka", "Ishijima", "OK-24"),
    ("Aizawa", "Asuka", "Ishijima", "OK-13"),
    ("Noto", "Asuka", "Ishijima", "OK-19"),
    ("Shimabara", "Oku", "Ishijima", "OK-22"),
    ("Ehime", "Oku", "Ishijima", "OK-14"),
    ("Haruno", "Oku", "Ishijima", "OK-16"),
    ("Tachibara", "Suzuka", "Ishijima", "OK-23"),
    ("Kiso", "Suzuka", "Ishijima", "OK-18"),
    ("Suzuka", "Suzuka", "Ishijima", "OK-32"),
    ("Ogasawara", "Ogasawara", "Ishijima", "OK-20"),
]

# Now let's look at the GIS data to understand the spatial layout
# The GIS CSV files should have the actual polygon data per prefecture
# But since we can't easily access them, let's use the SVG structure

# The key insight: the SVG has 289 polygons. The 3 main islands are:
# Harujima: ~81 polygons in y<600
# Ishijima: ~175 polygons in y 600-1100
# Yagikoshu: ~33 polygons in y>1100

# Let's compute the centroid of each island's landmass
for name, polys in islands.items():
    if not polys:
        continue
    # Weight by area proxy
    total_area = sum(p['area'] for p in polys)
    cx = sum(p['cx'] * p['area'] for p in polys) / total_area
    cy = sum(p['cy'] * p['area'] for p in polys) / total_area
    print(f"\n{name} centroid: ({cx:.0f}, {cy:.0f})")

# Now let's convert SVG coordinates to Image label coordinates
# The image is 850px wide, displayed at 850px
# SVG viewBox: 0 0 2002.689 1782.483
# Scale: 850 / 2002.689 = 0.4244

# For Image label with scale=-1:
# left = x * (-1) - 6 = -x - 6
# top = y * (-1) - 8 = -y - 8
# So x = -(left + 6) and y = -(top + 8)
# And left = svg_x * (850/2002.689), top = svg_y * (850/2002.689)

# Wait - the Image label template uses width for BOTH x and y scaling?
# Let me re-read: left = x * scale - 6, top = y * scale - 8
# With scale = -1, left = -x - 6, top = -y - 8
# For left to be positive, x must be negative.
# left = |x| - 6, top = |y| - 8

# So the mapping is:
# |x| = left + 6 = svg_x * (850/SVG_W) + 6
# |y| = top + 8 = svg_y * (850/SVG_W) + 8  (NOTE: y also scales by width, not height!)

# Wait, that doesn't seem right either. Let me check the Wikipedia template more carefully.
# The Wikipedia template uses x and y as fractions (0-1) of the image width.
# So x=0.5, y=0.5 would place the label at the center of a SQUARE image.
# For a non-square image, y can exceed 1.

# But the TALOD template is different - it uses pixel offsets.
# With scale=-1, the x and y values are negative pixel positions.
# left = |x| - 6, top = |y| - 8

# So to convert SVG coordinates to Image label x/y:
# svg_x maps to pixel position: px_x = svg_x * (850 / SVG_W)
# svg_y maps to pixel position: px_y = svg_y * (850 / SVG_H)  -- or is it SVG_W?

# Actually, in SVG, the viewBox defines the coordinate system, and the image is rendered
# at 850px wide. The height would be 850 * (SVG_H/SVG_W) = 850 * 0.8903 = 756.7px

# So the mapping is:
# px_x = svg_x * (850 / SVG_W)
# px_y = svg_y * (756.7 / SVG_H) = svg_y * (850 / SVG_W)  -- same scale factor!

# Wait no: px_y = svg_y * (img_height / SVG_H)
# img_height = 850 * (SVG_H / SVG_W) = 850 * 0.8903 = 756.7
# px_y = svg_y * (756.7 / SVG_H) = svg_y * (756.7 / 1782.483) = svg_y * 0.4244

# So both x and y use the same scale factor: 0.4244 = 850 / 2002.689

scale_x = 850 / SVG_W
scale_y = (850 * SVG_H / SVG_W) / SVG_H  # = 850 / SVG_W = same as scale_x

print(f"\nScale factor: {scale_x:.4f}")
print(f"Image dimensions: {850} x {850 * SVG_H / SVG_W:.1f}")

# So the Image label coordinates should be:
# x = -(px_x + 6) = -(svg_x * scale_x + 6)
# y = -(px_y + 8) = -(svg_y * scale_x + 8)

# Let's verify with one of the current values
# Aomori: x=-669, y=-685
# This means: left = 669 - 6 = 663, top = 685 - 8 = 677
# In SVG coords: svg_x = 663 / scale_x = 663 / 0.4244 = 1562.9
# svg_y = 677 / scale_x = 677 / 0.4244 = 1596.5
# That's in the southern part of the SVG (Yagikoshu area)
# But Aomori is listed as Nankai/Yagikoshu in the prefecture data!
# So actually the current coordinates might be roughly correct for Aomori being in the south

# Wait, let me reconsider. The Adonia map is FLIPPED - north on map = south in climate
# So "northern" Harujima might actually be at the BOTTOM of the SVG
# and "southern" Yagikoshu might be at the TOP

# Let me check: the current coordinates have Aomori at x=-669, y=-685
# which maps to SVG (1563, 1597) - that's in the lower-right area
# And Okami at x=-103, y=-243 which maps to SVG (242, 555) - that's in the upper-left area

# So Harujima (with Okami) IS at the top of the SVG, and Yagikoshu IS at the bottom
# This makes sense geographically even with the flipped map

# Let me now compute where each prefecture label should go based on the SVG
# I need to identify which polygons belong to which prefecture

# Since the SVG has no labels, I'll need to use the GIS data
# Let me check if there's a way to match polygons to prefectures

# Actually, let me take a step back. The user said "they're not aligned"
# and asked me to "check the svg to see where things should be"
# The most practical approach is to:
# 1. Open the SVG and visually identify the major regions
# 2. Compute approximate centroids for each prefecture area
# 3. Convert to Image label coordinates

# Let me compute the centroids of the major landmasses and their sub-regions
# by clustering the polygon centroids

# For Harujima (y < 600):
harujima_polys = [p for p in poly_data if p['cy'] < 600]
print(f"\n\nHarujima polygons: {len(harujima_polys)}")

# Cluster by x-position to find sub-regions
# Okami region (east): x < 400
# Urakawa region (west): x > 400
# Minami Harujima (south): y > 400

# Let's just print all Harujima polygon centroids sorted by position
harujima_polys.sort(key=lambda p: (p['cy'], p['cx']))
print("\nHarujima polygons sorted by y then x:")
for p in harujima_polys[:30]:
    print(f"  idx={p['idx']:3d}  cx={p['cx']:7.1f}  cy={p['cy']:7.1f}  area={p['area']:5d}")

# For Ishijima (600 <= y < 1100):
ishijima_polys = [p for p in poly_data if 600 <= p['cy'] < 1100]
ishijima_polys.sort(key=lambda p: (p['cy'], p['cx']))
print(f"\nIshijima polygons: {len(ishijima_polys)}")
print("Ishijima polygons sorted by y then x:")
for p in ishijima_polys[:30]:
    print(f"  idx={p['idx']:3d}  cx={p['cx']:7.1f}  cy={p['cy']:7.1f}  area={p['area']:5d}")

# For Yagikoshu (y >= 1100):
yagikoshu_polys = [p for p in poly_data if p['cy'] >= 1100]
yagikoshu_polys.sort(key=lambda p: (p['cy'], p['cx']))
print(f"\nYagikoshu polygons: {len(yagikoshu_polys)}")
print("Yagikoshu polygons sorted by y then x:")
for p in yagikoshu_polys[:30]:
    print(f"  idx={p['idx']:3d}  cx={p['cx']:7.1f}  cy={p['cy']:7.1f}  area={p['area']:5d}")
