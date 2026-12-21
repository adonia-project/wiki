import re
import sys

with open(r'B:\02_GIT CONNECTED\wiki\prefectures_wikipedia_style.svg', 'r', encoding='utf-8') as f:
    content = f.read()

# Find all polygon elements with their full attributes
all_polys = re.findall(r'<polygon([^>]*)>', content)
print(f'Total polygons: {len(all_polys)}')

# Extract fill colors and first point (approximate centroid)
unique_fills = set()
for i, p in enumerate(all_polys[:20]):
    fill_match = re.search(r'fill="([^"]*)"', p)
    points_match = re.search(r'points="([^"]*)"', p)
    fill = fill_match.group(1) if fill_match else 'none'
    if fill_match:
        unique_fills.add(fill)
    # Get first coordinate pair
    if points_match:
        pts = points_match.group(1).split()
        first_x, first_y = pts[0], pts[1]
        print(f'  {i}: fill={fill}, first_point=({first_x}, {first_y})')
    else:
        print(f'  {i}: fill={fill}, no points')

print(f'\nUnique fills in first 20: {unique_fills}')

# Now let's compute centroids for ALL polygons and group by fill color
centroids = []
for i, p in enumerate(all_polys):
    fill_match = re.search(r'fill="([^"]*)"', p)
    points_match = re.search(r'points="([^"]*)"', p)
    fill = fill_match.group(1) if fill_match else 'none'
    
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
            centroids.append((i, fill, cx, cy, len(xs)))

# Group by fill color
from collections import defaultdict
by_fill = defaultdict(list)
for i, fill, cx, cy, npts in centroids:
    by_fill[fill].append((i, cx, cy, npts))

print(f'\nFill color groups:')
for fill, items in sorted(by_fill.items()):
    print(f'  {fill}: {len(items)} polygons')
    # Show the largest polygon for each fill (likely the main prefecture)
    items_sorted = sorted(items, key=lambda x: x[3], reverse=True)
    for idx, cx, cy, npts in items_sorted[:3]:
        print(f'    polygon {idx}: centroid=({cx:.1f}, {cy:.1f}), {npts} points')
