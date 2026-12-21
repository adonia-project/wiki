import re
from collections import defaultdict

with open(r'B:\02_GIT CONNECTED\wiki\prefectures_wikipedia_style.svg', 'r', encoding='utf-8') as f:
    content = f.read()

# Find all polygon elements with their full attributes
all_polys = re.findall(r'<polygon([^>]*)>', content)
print(f'Total polygons: {len(all_polys)}')

# Compute centroids for ALL polygons
centroids = []
for i, p in enumerate(all_polys):
    points_match = re.search(r'points="([^"]*)"', p)
    
    if points_match:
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
            centroids.append((i, cx, cy, len(xs)))

# Sort by polygon size (number of points) - largest first
centroids.sort(key=lambda x: x[3], reverse=True)

# The SVG viewBox is 0 0 2002.689 1782.483
# The image is 850px wide in the template
# Scale factor: 850 / 2002.689 = 0.4244
# But the Image label template uses different coordinates

# Let's just print the top 50 largest polygons with their centroids
print(f'\nTop 50 largest polygons (by point count):')
print(f'{"Idx":>4} {"CX":>8} {"CY":>8} {"Pts":>6}')
for i, cx, cy, npts in centroids[:50]:
    print(f'{i:>4} {cx:>8.1f} {cy:>8.1f} {npts:>6}')

# Now let's group by approximate position to identify the 3 main islands
# Harujima (north), Ishijima (central), Yagikoshu (south)
# Based on the SVG coordinate system (y increases downward in SVG)
# Northern island = smaller y values
# Southern island = larger y values

print(f'\n\nApproximate island grouping by y-coordinate:')
north = [(i, cx, cy, n) for i, cx, cy, n in centroids if cy < 600]
central = [(i, cx, cy, n) for i, cx, cy, n in centroids if 600 <= cy < 1100]
south = [(i, cx, cy, n) for i, cx, cy, n in centroids if cy >= 1100]

print(f'Northern (y<600): {len(north)} polygons')
for i, cx, cy, n in sorted(north, key=lambda x: x[3], reverse=True)[:10]:
    print(f'  polygon {i}: ({cx:.0f}, {cy:.0f}), {n} pts')

print(f'Central (600<=y<1100): {len(central)} polygons')
for i, cx, cy, n in sorted(central, key=lambda x: x[3], reverse=True)[:10]:
    print(f'  polygon {i}: ({cx:.0f}, {cy:.0f}), {n} pts')

print(f'Southern (y>=1100): {len(south)} polygons')
for i, cx, cy, n in sorted(south, key=lambda x: x[3], reverse=True)[:10]:
    print(f'  polygon {i}: ({cx:.0f}, {cy:.0f}), {n} pts')
