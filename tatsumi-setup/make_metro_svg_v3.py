import geopandas as gpd
import pandas as pd
import sys, os
from shapely.ops import unary_union, clip_by_rect
from shapely.geometry import box
sys.stdout.reconfigure(encoding='utf-8')

# Read metro data
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
stations = gpd.read_file(stations_path)
lines = gpd.read_file(lines_path, layer='Pkami Metro')

# Read ALL municipal borders (OK-01)
muni_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\00_MUNI FINAL\OK-01.gpkg'
muni = gpd.read_file(muni_path)

# Read prefecture borders
pref_dir = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\OKAIKEN PREFECTURES'
pref_files = [f for f in os.listdir(pref_dir) if f.endswith('.gpkg')]
pref_all = []
for f in pref_files:
    gdf = gpd.read_file(os.path.join(pref_dir, f))
    pref_all.append(gdf)
pref_all = gpd.GeoDataFrame(pd.concat(pref_all, ignore_index=True), crs=pref_all[0].crs)
pref_all = pref_all.to_crs(epsg=4326)

# FIXED VIEW BOUNDS — based on metro area + buffer, NOT on municipal bounds
# This keeps the zoom level Carl likes
metro_bounds = lines.total_bounds  # [minx, miny, maxx, maxy]
buffer = 0.12
view_min_lon = metro_bounds[0] - buffer
view_max_lon = metro_bounds[2] + buffer
view_min_lat = metro_bounds[1] - buffer
view_max_lat = metro_bounds[3] + buffer

# Clip all municipalities to the view bounds
view_box = box(view_min_lon, view_min_lat, view_max_lon, view_max_lat)
muni_clipped = muni.copy()
muni_clipped['geometry'] = muni_clipped.geometry.intersection(view_box)
muni_clipped = muni_clipped[~muni_clipped.geometry.is_empty]

# Clip prefectures to view bounds
pref_clipped = pref_all.copy()
pref_clipped['geometry'] = pref_clipped.geometry.intersection(view_box)
pref_clipped = pref_clipped[~pref_clipped.geometry.is_empty]

print(f"Municipalities clipped to view: {len(muni_clipped)}")
print(f"Prefecture borders clipped to view: {len(pref_clipped)}")
print(f"View bounds: ({view_min_lon:.2f},{view_min_lat:.2f})-({view_max_lon:.2f},{view_max_lat:.2f})")

# Use fixed view bounds for SVG
min_lon, min_lat = view_min_lon, view_min_lat
max_lon, max_lat = view_max_lon, view_max_lat

# SVG dimensions
WIDTH = 1200
HEIGHT = 800
PADDING = 50

lon_range = max_lon - min_lon
lat_range = max_lat - min_lat
scale_x = (WIDTH - 2 * PADDING) / lon_range
scale_y = (HEIGHT - 2 * PADDING) / lat_range
scale = min(scale_x, scale_y)

offset_x = (WIDTH - lon_range * scale) / 2
offset_y = (HEIGHT - lat_range * scale) / 2

def to_svg(lon, lat):
    x = offset_x + (lon - min_lon) * scale
    y = HEIGHT - offset_y - (lat - min_lat) * scale
    return x, y

def geom_to_svg_path(geom):
    if geom is None or geom.is_empty:
        return ""
    if geom.geom_type == 'Polygon':
        ext = list(geom.exterior.coords)
        if len(ext) < 3:
            return ""
        sx, sy = to_svg(ext[0][0], ext[0][1])
        path = f"M {sx:.1f} {sy:.1f}"
        for x, y in ext[1:]:
            sx, sy = to_svg(x, y)
            path += f" L {sx:.1f} {sy:.1f}"
        path += " Z"
        for interior in geom.interiors:
            ints = list(interior.coords)
            if len(ints) < 3:
                continue
            sx, sy = to_svg(ints[0][0], ints[0][1])
            path += f" M {sx:.1f} {sy:.1f}"
            for x, y in ints[1:]:
                sx, sy = to_svg(x, y)
                path += f" L {sx:.1f} {sy:.1f}"
            path += " Z"
        return path
    elif geom.geom_type == 'MultiPolygon':
        return " ".join(geom_to_svg_path(p) for p in geom.geoms)
    elif geom.geom_type == 'LineString':
        coords = list(geom.coords)
        sx, sy = to_svg(coords[0][0], coords[0][1])
        path = f"M {sx:.1f} {sy:.1f}"
        for x, y in coords[1:]:
            sx, sy = to_svg(x, y)
            path += f" L {sx:.1f} {sy:.1f}"
        return path
    elif geom.geom_type == 'MultiLineString':
        return " ".join(geom_to_svg_path(l) for l in geom.geoms)
    elif geom.geom_type == 'GeometryCollection':
        return " ".join(geom_to_svg_path(g) for g in geom.geoms)
    return ""

# Build SVG
svg = []
svg.append(f'<?xml version="1.0" encoding="UTF-8"?>')
svg.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" font-family="Helvetica,Arial,sans-serif;">')

# Sea background — explicit rectangle so it renders everywhere
svg.append(f'<rect x="0" y="0" width="{WIDTH}" height="{HEIGHT}" fill="#b3d9ff"/>')

# Title
svg.append(f'<text x="{WIDTH/2}" y="30" text-anchor="middle" font-size="20" font-weight="bold" fill="#333">Okami Metro</text>')

# Draw ALL prefecture land masses first (white fill) — these are land, not sea
for _, row in pref_clipped.iterrows():
    geom = row.geometry
    if geom and not geom.is_empty:
        path = geom_to_svg_path(geom)
        if path:
            svg.append(f'<path d="{path}" fill="#f5f0e8" stroke="none" />')

# Draw prefecture borders (thin dashed gray)
for _, row in pref_clipped.iterrows():
    geom = row.geometry
    if geom and not geom.is_empty:
        path = geom_to_svg_path(geom)
        if path:
            svg.append(f'<path d="{path}" fill="none" stroke="#777" stroke-width="0.8" stroke-dasharray="4,2" opacity="0.6"/>')

# Draw municipal borders (thin gray)
for _, row in muni_clipped.iterrows():
    geom = row.geometry
    if geom and not geom.is_empty:
        path = geom_to_svg_path(geom)
        if path:
            svg.append(f'<path d="{path}" fill="none" stroke="#aaa" stroke-width="0.8" opacity="0.5"/>')

# Draw metro lines
for _, row in lines.iterrows():
    color = str(row.get('line_color', '')).strip()
    coords = list(row.geometry.coords)
    points = " ".join([f"{to_svg(x, y)[0]:.1f},{to_svg(x, y)[1]:.1f}" for x, y in coords])
    svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" opacity="0.85"/>')

# Draw station markers
for _, row in stations.iterrows():
    x, y = to_svg(row.geometry.x, row.geometry.y)
    name = str(row.get('name_en', '')).strip()
    is_interchange = '(' in name and ')' in name
    if is_interchange:
        svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="white" stroke="#333" stroke-width="1.5"/>')
    else:
        svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.5" fill="white" stroke="#666" stroke-width="1"/>')

# Legend
legend_x = WIDTH - 175
legend_y = HEIGHT - 220
svg.append(f'<rect x="{legend_x - 10}" y="{legend_y - 20}" width="165" height="210" fill="white" stroke="#ccc" stroke-width="1" rx="4" opacity="0.9"/>')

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
    svg.append(f'<line x1="{legend_x}" y1="{ly}" x2="{legend_x + 20}" y2="{ly}" stroke="{color}" stroke-width="3" stroke-linecap="round"/>')
    svg.append(f'<text x="{legend_x + 26}" y="{ly + 3}" font-size="9" fill="#333">{code} — {name}</text>')

svg.append('</svg>')

svg_content = "\n".join(svg)
output_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\Okami Metro Map.svg'
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(svg_content)

print(f"SVG written: {len(svg_content)} bytes ({len(svg_content)/1024:.0f} KB)")
print(f"Municipalities (clipped): {len(muni_clipped)}")
print(f"Prefecture borders (clipped): {len(pref_clipped)}")
print(f"Metro lines: {len(lines)}")
print(f"Stations: {len(stations)}")
