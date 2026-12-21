import geopandas as gpd
import pandas as pd
import sys, os
from shapely.ops import unary_union
sys.stdout.reconfigure(encoding='utf-8')

# Read metro data
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
stations = gpd.read_file(stations_path)
lines = gpd.read_file(lines_path, layer='Pkami Metro')

# Read municipal borders for Okami Metropolis (OK-01)
muni_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\00_MUNI FINAL\OK-01.gpkg'
muni = gpd.read_file(muni_path)

# Read prefecture borders — need to reproject from Robinson to WGS84
pref_dir = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\OKAIKEN PREFECTURES'
pref_files = [f for f in os.listdir(pref_dir) if f.endswith('.gpkg')]
pref_all = []
for f in pref_files:
    gdf = gpd.read_file(os.path.join(pref_dir, f))
    pref_all.append(gdf)
pref_all = gpd.GeoDataFrame(pd.concat(pref_all, ignore_index=True), crs=pref_all[0].crs)
pref_all = pref_all.to_crs(epsg=4326)

# Filter to only prefectures near Okami (within bounds of metro + buffer)
metro_bounds = lines.total_bounds  # [minx, miny, maxx, maxy]
buffer = 0.5  # ~50km buffer
pref_near = pref_all.cx[metro_bounds[0]-buffer:metro_bounds[2]+buffer, 
                        metro_bounds[1]-buffer:metro_bounds[3]+buffer]

# Also read the country outline for the sea/land
okaiken_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Okaiken.geojson'
okaiken = gpd.read_file(okaiken_path).to_crs(epsg=4326)

# Compute bounds for the SVG
# Use the municipal borders bounds (they're in the same CRS as metro)
all_bounds = muni.total_bounds
min_lon, min_lat, max_lon, max_lat = all_bounds

# SVG dimensions
WIDTH = 1200
HEIGHT = 800
PADDING = 40

# Scale to fit
lon_range = max_lon - min_lon
lat_range = max_lat - min_lat
scale_x = (WIDTH - 2 * PADDING) / lon_range
scale_y = (HEIGHT - 2 * PADDING) / lat_range
scale = min(scale_x, scale_y)

# Offset to center
offset_x = (WIDTH - lon_range * scale) / 2
offset_y = (HEIGHT - lat_range * scale) / 2

def to_svg(lon, lat):
    x = offset_x + (lon - min_lon) * scale
    y = HEIGHT - offset_y - (lat - min_lat) * scale
    return x, y

def geom_to_svg_path(geom):
    """Convert a shapely geometry to SVG path data."""
    if geom.geom_type == 'Polygon':
        ext = list(geom.exterior.coords)
        path = f"M {to_svg(ext[0][0], ext[0][1])[0]:.1f} {to_svg(ext[0][0], ext[0][1])[1]:.1f}"
        for x, y in ext[1:]:
            sx, sy = to_svg(x, y)
            path += f" L {sx:.1f} {sy:.1f}"
        path += " Z"
        for interior in geom.interiors:
            ints = list(interior.coords)
            path += f" M {to_svg(ints[0][0], ints[0][1])[0]:.1f} {to_svg(ints[0][0], ints[0][1])[1]:.1f}"
            for x, y in ints[1:]:
                sx, sy = to_svg(x, y)
                path += f" L {sx:.1f} {sy:.1f}"
            path += " Z"
        return path
    elif geom.geom_type == 'MultiPolygon':
        paths = []
        for poly in geom.geoms:
            paths.append(geom_to_svg_path(poly))
        return " ".join(paths)
    elif geom.geom_type == 'LineString':
        coords = list(geom.coords)
        path = f"M {to_svg(coords[0][0], coords[0][1])[0]:.1f} {to_svg(coords[0][0], coords[0][1])[1]:.1f}"
        for x, y in coords[1:]:
            sx, sy = to_svg(x, y)
            path += f" L {sx:.1f} {sy:.1f}"
        return path
    elif geom.geom_type == 'MultiLineString':
        paths = []
        for line in geom.geoms:
            paths.append(geom_to_svg_path(line))
        return " ".join(paths)
    return ""

# Build SVG
svg = []
svg.append(f'<?xml version="1.0" encoding="UTF-8"?>')
svg.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" style="background:#b3d9ff;font-family:Helvetica,Arial,sans-serif;">')

# Title
svg.append(f'<text x="{WIDTH/2}" y="30" text-anchor="middle" font-size="20" font-weight="bold" fill="#333">Okami Metro</text>')

# Draw sea background (already set via style)
# Draw land mass from municipal borders (union)
land_union = unary_union(muni.geometry)
svg.append(f'<path d="{geom_to_svg_path(land_union)}" fill="#f5f0e8" stroke="none" />')

# Draw prefecture borders (thick gray)
for _, row in pref_near.iterrows():
    geom = row.geometry
    if geom and not geom.is_empty:
        path = geom_to_svg_path(geom)
        if path:
            svg.append(f'<path d="{path}" fill="none" stroke="#888" stroke-width="1.5" stroke-dasharray="4,2" opacity="0.6"/>')

# Draw municipal borders (thin gray)
for _, row in muni.iterrows():
    geom = row.geometry
    if geom and not geom.is_empty:
        path = geom_to_svg_path(geom)
        if path:
            svg.append(f'<path d="{path}" fill="none" stroke="#bbb" stroke-width="0.8" opacity="0.5"/>')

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

print(f"SVG written: {len(svg_content)} bytes")
print(f"Land polygons: {len(muni)} municipalities")
print(f"Prefecture borders: {len(pref_near)}")
print(f"Metro lines: {len(lines)}")
print(f"Stations: {len(stations)}")
