import sys
sys.stdout.reconfigure(encoding='utf-8')
import geopandas as gpd
import math

# Read data
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(stations_path)
lines = gpd.read_file(lines_path, layer='Pkami Metro')

# Get bounds
all_lons = []
all_lats = []
for _, row in lines.iterrows():
    coords = list(row.geometry.coords)
    for x, y in coords:
        all_lons.append(x)
        all_lats.append(y)

min_lon, max_lon = min(all_lons), max(all_lons)
min_lat, max_lat = min(all_lats), max(all_lats)

# SVG dimensions
WIDTH = 1200
HEIGHT = 800
PADDING = 40

# Scale
lon_range = max_lon - min_lon
lat_range = max_lat - min_lat
scale_x = (WIDTH - 2 * PADDING) / lon_range
scale_y = (HEIGHT - 2 * PADDING) / lat_range
scale = min(scale_x, scale_y)

def to_svg(lon, lat):
    x = PADDING + (lon - min_lon) * scale
    y = HEIGHT - PADDING - (lat - min_lat) * scale  # flip Y
    return x, y

# Build SVG
svg_parts = []
svg_parts.append(f'<?xml version="1.0" encoding="UTF-8"?>')
svg_parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" style="background:#ffffff;font-family:Helvetica,Arial,sans-serif;">')

# Title
svg_parts.append(f'<text x="{WIDTH/2}" y="30" text-anchor="middle" font-size="20" font-weight="bold" fill="#333">Okami Metro</text>')

# Draw lines
for _, row in lines.iterrows():
    lc = str(row.get('letter code', '')).strip()
    color = str(row.get('line_color', '')).strip()
    name = str(row.get('Name', '')).strip()
    coords = list(row.geometry.coords)
    
    points = []
    for lon, lat in coords:
        x, y = to_svg(lon, lat)
        points.append(f'{x:.1f},{y:.1f}')
    
    polyline = f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" opacity="0.85"/>'
    svg_parts.append(polyline)

# Draw station markers (no labels)
for _, row in stations.iterrows():
    x, y = to_svg(row.geometry.x, row.geometry.y)
    lc = str(row.get('line_code', '')).strip()
    
    # Get line color
    line_row = lines[lines['letter code'].astype(str).str.strip() == lc]
    if len(line_row) > 0:
        color = str(line_row.iloc[0].get('line_color', '#999')).strip()
    else:
        color = '#999'
    
    # Check if interchange (has (X) in name)
    name = str(row.get('name_en', '')).strip()
    is_interchange = '(' in name and ')' in name
    
    if is_interchange:
        svg_parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="white" stroke="#333" stroke-width="1.5"/>')
    else:
        svg_parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.5" fill="white" stroke="{color}" stroke-width="1.2"/>')

# Legend
legend_x = WIDTH - 180
legend_y = HEIGHT - 220
svg_parts.append(f'<rect x="{legend_x - 10}" y="{legend_y - 20}" width="170" height="210" fill="white" stroke="#ccc" stroke-width="1" rx="4"/>')

line_names = [
    ('M', 'Miyoshi Line', '#9370DB'),
    ('T', 'Tozai Line', '#f4a460'),
    ('A', 'Asahi Line', '#32cd32'),
    ('C', 'Chūō Line', '#009e60'),
    ('B', 'Nanboku Line', '#4169E1'),
    ('K', 'Tokuyama Line', '#910f91'),
    ('N', 'Nagata Line', '#ff0099'),
    ('I', 'Imaichi Line', '#d46f09'),
    ('S', 'Shitayanagi Line', '#ffd700'),
    ('D', 'Tedorigawa Line', '#663300'),
    ('H', 'Hitotsubashi Line', '#dc143c'),
    ('G', 'Tokushige Line', '#008080'),
    ('P', 'Nankō Port Town', '#71a7d8'),
]

for i, (code, name, color) in enumerate(line_names):
    ly = legend_y + i * 15
    svg_parts.append(f'<line x1="{legend_x}" y1="{ly}" x2="{legend_x + 20}" y2="{ly}" stroke="{color}" stroke-width="3" stroke-linecap="round"/>')
    svg_parts.append(f'<text x="{legend_x + 26}" y="{ly + 3}" font-size="9" fill="#333">{code} — {name}</text>')

svg_parts.append('</svg>')

svg_content = '\n'.join(svg_parts)
output_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\Okami Metro Map.svg'
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(svg_content)

print(f"SVG written: {len(svg_content)} bytes (no station labels)")
print(f"Station markers: {len(stations)} (interchanges larger, regular smaller)")
print(f"Lines: {len(lines)}")
