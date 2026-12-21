#!/usr/bin/env python3
"""
Generate an SVG schematic map of the Okami Metro system from GeoPackage data.
"""

import sys
sys.stdout.reconfigure(encoding='utf-8')

import re
import geopandas as gpd
from shapely.geometry import LineString, MultiLineString

# ============================================================
# File paths
# ============================================================
STATIONS_PATH = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
LINES_PATH    = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
OUTPUT_PATH   = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\Okami Metro Map.svg'

LINES_LAYER = 'Pkami Metro'

# Known line codes for parsing interchange suffixes
LINE_CODES = {'M', 'T', 'A', 'C', 'B', 'K', 'N', 'I', 'S', 'D', 'H', 'G', 'P'}

# Shinkansen / OR connection stations (match by base name)
SHINKANSEN_STATIONS = {'Okami Chuo', 'Imaichi-Meimon', 'Minami Okami'}

# SVG dimensions
VIEW_W = 1200
VIEW_H = 800
PAD = 50
TITLE_H = 40
LEGEND_W = 240
LEGEND_PAD = 15

# ============================================================
# Read data
# ============================================================
print("Reading station data...")
stations_gdf = gpd.read_file(STATIONS_PATH)
print(f"  {len(stations_gdf)} stations loaded")

print("Reading line data...")
lines_gdf = gpd.read_file(LINES_PATH, layer=LINES_LAYER)
print(f"  {len(lines_gdf)} lines loaded")

# ============================================================
# Build line info dict
# ============================================================
line_info = {}
for _, row in lines_gdf.iterrows():
    code = row['letter code']
    line_info[code] = {
        'name': row['Name'],
        'color': row['line_color'],
        'geometry': row.geometry,
    }

# ============================================================
# Compute coordinate bounds (from both stations and lines)
# ============================================================
all_bounds = [stations_gdf.total_bounds, lines_gdf.total_bounds]
min_lon = min(b[0] for b in all_bounds)
min_lat = min(b[1] for b in all_bounds)
max_lon = max(b[2] for b in all_bounds)
max_lat = max(b[3] for b in all_bounds)

print(f"Geographic bounds: lon [{min_lon:.6f}, {max_lon:.6f}], lat [{min_lat:.6f}, {max_lat:.6f}]")

# ============================================================
# Compute scale and offset to fit data in viewBox
# ============================================================
# Usable area (leave room for title at top, legend at bottom-right)
usable_x = PAD
usable_y = PAD + TITLE_H
usable_w = VIEW_W - 2 * PAD
usable_h = VIEW_H - 2 * PAD - TITLE_H

data_w = max_lon - min_lon
data_h = max_lat - min_lat

# Uniform scale to preserve aspect ratio
scale_x = usable_w / data_w
scale_y = usable_h / data_h
scale = min(scale_x, scale_y)

# Center the data in the usable area
rendered_w = data_w * scale
rendered_h = data_h * scale
offset_x = usable_x + (usable_w - rendered_w) / 2
offset_y = usable_y + (usable_h - rendered_h) / 2

def transform(lon, lat):
    """Convert lon/lat to SVG coordinates (flip Y axis)."""
    x = offset_x + (lon - min_lon) * scale
    y = offset_y + (max_lat - lat) * scale  # flip Y
    return x, y

print(f"Scale: {scale:.2f} px/degree, offset: ({offset_x:.1f}, {offset_y:.1f})")

# ============================================================
# Identify interchange stations
# ============================================================
# Parse base name by stripping "(X)" line-code suffix
LINE_CODE_SUFFIX_RE = re.compile(r'\s*\(([A-Z])\)\s*$')

def get_base_name(name_en):
    """Strip the line-code suffix from a station name."""
    m = LINE_CODE_SUFFIX_RE.search(name_en)
    if m and m.group(1) in LINE_CODES:
        return LINE_CODE_SUFFIX_RE.sub('', name_en).strip()
    return name_en.strip()

# Add base_name column
stations_gdf['base_name'] = stations_gdf['name_en'].apply(get_base_name)

# Group by base_name to find interchanges (stations on multiple lines)
base_name_lines = {}
for _, row in stations_gdf.iterrows():
    bn = row['base_name']
    if bn not in base_name_lines:
        base_name_lines[bn] = set()
    base_name_lines[bn].add(row['line_code'])

# A station is an interchange if its base name appears on 2+ lines
interchange_base_names = {bn for bn, lines in base_name_lines.items() if len(lines) >= 2}

# Also, stations with "(X)" suffix are explicitly marked as interchanges
# (they are already included in the above since the same base name appears on multiple lines)

# Build set of station_ids that are interchanges
interchange_ids = set()
for _, row in stations_gdf.iterrows():
    if row['base_name'] in interchange_base_names:
        interchange_ids.add(row['station_id'])

print(f"Interchange stations (base names): {len(interchange_base_names)}")
print(f"Interchange station entries: {len(interchange_ids)}")

# ============================================================
# Identify terminus stations (first and last on each line)
# ============================================================
terminus_ids = set()
for lc in stations_gdf['line_code'].unique():
    line_stations = stations_gdf[stations_gdf['line_code'] == lc].sort_values('sequence')
    if len(line_stations) > 0:
        terminus_ids.add(line_stations.iloc[0]['station_id'])
        terminus_ids.add(line_stations.iloc[-1]['station_id'])

print(f"Terminus station entries: {len(terminus_ids)}")

# ============================================================
# Determine which stations to label
# ============================================================
# Label: interchanges, terminus stations, and Shinkansen/OR connection stations
def should_label(row):
    base = row['base_name']
    if row['station_id'] in interchange_ids:
        return True
    if row['station_id'] in terminus_ids:
        return True
    # Check Shinkansen/OR connection (match by base name)
    for shinkansen in SHINKANSEN_STATIONS:
        if shinkansen.lower() in base.lower():
            return True
    return False

# For interchange stations, we want to label them once (not once per line)
# Group interchange station entries by base_name and compute average position
interchange_positions = {}  # base_name -> (avg_x, avg_y, set_of_line_codes)
for _, row in stations_gdf.iterrows():
    if row['station_id'] in interchange_ids:
        bn = row['base_name']
        x, y = transform(row['lon'], row['lat'])
        if bn not in interchange_positions:
            interchange_positions[bn] = {'xs': [], 'ys': [], 'lines': set()}
        interchange_positions[bn]['xs'].append(x)
        interchange_positions[bn]['ys'].append(y)
        interchange_positions[bn]['lines'].add(row['line_code'])

# Compute average position for each interchange
interchange_avg_pos = {}
for bn, data in interchange_positions.items():
    avg_x = sum(data['xs']) / len(data['xs'])
    avg_y = sum(data['ys']) / len(data['ys'])
    interchange_avg_pos[bn] = (avg_x, avg_y, data['lines'])

# ============================================================
# Generate SVG elements
# ============================================================
svg_parts = []

# SVG header
svg_parts.append(f'<?xml version="1.0" encoding="UTF-8"?>')
svg_parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VIEW_W} {VIEW_H}" '
                 f'font-family="Helvetica, Arial, sans-serif">')

# Background
svg_parts.append(f'  <rect width="{VIEW_W}" height="{VIEW_H}" fill="white"/>')

# Title
svg_parts.append(f'  <text x="{VIEW_W / 2}" y="30" text-anchor="middle" '
                 f'font-size="22" font-weight="bold" fill="#333">Okami Metro</text>')

# ---- Line paths ----
svg_parts.append('  <g id="lines" stroke-linecap="round" stroke-linejoin="round" fill="none">')
for _, row in lines_gdf.iterrows():
    code = row['letter code']
    color = row['line_color']
    geom = row.geometry

    if geom.geom_type == 'LineString':
        coords = list(geom.coords)
    elif geom.geom_type == 'MultiLineString':
        coords = []
        for part in geom.geoms:
            coords.extend(list(part.coords))
            coords.append(None)  # separator for move command
    else:
        print(f"  Skipping unknown geometry type: {geom.geom_type} for line {code}")
        continue

    path_parts = []
    for i, coord in enumerate(coords):
        if coord is None:
            continue
        if i == 0 or coords[i - 1] is None:
            x, y = transform(coord[0], coord[1])
            path_parts.append(f'M{x:.1f},{y:.1f}')
        else:
            x, y = transform(coord[0], coord[1])
            path_parts.append(f'L{x:.1f},{y:.1f}')

    path_d = ' '.join(path_parts)
    svg_parts.append(f'    <path d="{path_d}" stroke="{color}" stroke-width="3.5"/>')

svg_parts.append('  </g>')

# ---- Station markers ----
svg_parts.append('  <g id="stations">')

# Regular stations first (so interchanges are drawn on top)
for _, row in stations_gdf.iterrows():
    if row['station_id'] in interchange_ids:
        continue
    x, y = transform(row['lon'], row['lat'])
    color = line_info.get(row['line_code'], {}).get('color', '#888888')
    svg_parts.append(f'    <circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="white" stroke="{color}" stroke-width="2"/>')

# Interchange stations (drawn at average position, once per base name)
for bn, (avg_x, avg_y, lines) in sorted(interchange_avg_pos.items()):
    svg_parts.append(f'    <circle cx="{avg_x:.1f}" cy="{avg_y:.1f}" r="5.5" fill="white" stroke="#333" stroke-width="2"/>')

svg_parts.append('  </g>')

# ---- Station labels ----
svg_parts.append('  <g id="labels" font-size="9" fill="#222" '
                 'paint-order="stroke fill" stroke="white" stroke-width="3" stroke-linejoin="round">')

labeled_positions = []  # for overlap avoidance

def label_fits(x, y, text, anchor="start"):
    """Simple overlap check: estimate label bounding box and check against existing labels."""
    w = len(text) * 5.0  # rough estimate
    h = 10
    if anchor == "start":
        bx0, by0, bx1, by1 = x, y - h, x + w, y
    elif anchor == "end":
        bx0, by0, bx1, by1 = x - w, y - h, x, y
    else:
        bx0, by0, bx1, by1 = x - w/2, y - h, x + w/2, y
    for (lx0, ly0, lx1, ly1) in labeled_positions:
        if bx0 < lx1 and bx1 > lx0 and by0 < ly1 and by1 > ly0:
            return False
    return True

def add_label(x, y, text):
    """Add a label with smart placement to avoid overlaps."""
    # Try right, then left, then above, then below
    offsets = [
        (7, 3, "start"),
        (-7, 3, "end"),
        (0, -8, "middle"),
        (0, 14, "middle"),
    ]
    for dx, dy, anchor in offsets:
        lx = x + dx
        ly = y + dy
        if label_fits(lx, ly, text, anchor):
            svg_parts.append(f'    <text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}">{text}</text>')
            # Record bounding box
            w = len(text) * 5.0
            h = 10
            if anchor == "start":
                labeled_positions.append((lx, ly - h, lx + w, ly))
            elif anchor == "end":
                labeled_positions.append((lx - w, ly - h, lx, ly))
            else:
                labeled_positions.append((lx - w/2, ly - h, lx + w/2, ly))
            return True
    # If all positions overlap, just place to the right anyway
    svg_parts.append(f'    <text x="{x + 7:.1f}" y="{y + 3:.1f}" text-anchor="start">{text}</text>')
    return True

# Label interchange stations (once per base name)
for bn, (avg_x, avg_y, lines) in sorted(interchange_avg_pos.items()):
    # Use the base name as the label
    label_text = bn
    # Add Shinkansen marker for special stations
    is_shinkansen = any(s.lower() in bn.lower() for s in SHINKANSEN_STATIONS)
    if is_shinkansen:
        label_text = bn + " ★"
    add_label(avg_x, avg_y, label_text)

# Label terminus stations that are NOT interchanges
for lc in sorted(stations_gdf['line_code'].unique()):
    line_stations = stations_gdf[stations_gdf['line_code'] == lc].sort_values('sequence')
    if len(line_stations) == 0:
        continue
    for idx in [0, -1]:
        row = line_stations.iloc[idx]
        if row['station_id'] in interchange_ids:
            continue  # already labeled as interchange
        x, y = transform(row['lon'], row['lat'])
        label_text = row['base_name']
        add_label(x, y, label_text)

# Label Shinkansen/OR connection stations that might not be interchanges
for _, row in stations_gdf.iterrows():
    if row['station_id'] in interchange_ids:
        continue  # already labeled
    if row['station_id'] in terminus_ids:
        continue  # already labeled
    bn = row['base_name']
    for shinkansen in SHINKANSEN_STATIONS:
        if shinkansen.lower() in bn.lower():
            x, y = transform(row['lon'], row['lat'])
            add_label(x, y, bn + " ★")
            break

svg_parts.append('  </g>')

# ---- Legend ----
legend_x = VIEW_W - LEGEND_W - PAD
legend_y = VIEW_H - 2 * PAD - len(line_info) * 20 - 2 * LEGEND_PAD
legend_h = len(line_info) * 20 + 2 * LEGEND_PAD

# Adjust if legend would go off the top
if legend_y < TITLE_H + PAD:
    legend_y = TITLE_H + PAD

svg_parts.append(f'  <g id="legend" transform="translate({legend_x}, {legend_y})">')
svg_parts.append(f'    <rect x="0" y="0" width="{LEGEND_W}" height="{legend_h}" '
                 f'fill="white" fill-opacity="0.92" stroke="#ccc" stroke-width="1" rx="6"/>')
svg_parts.append(f'    <text x="{LEGEND_PAD}" y="{LEGEND_PAD + 10}" font-size="11" font-weight="bold" fill="#333">Lines</text>')

for i, (code, info) in enumerate(sorted(line_info.items())):
    ly = LEGEND_PAD + 25 + i * 20
    color = info['color']
    name = info['name']
    svg_parts.append(f'    <line x1="{LEGEND_PAD}" y1="{ly}" x2="{LEGEND_PAD + 25}" y2="{ly}" '
                     f'stroke="{color}" stroke-width="3.5" stroke-linecap="round"/>')
    svg_parts.append(f'    <text x="{LEGEND_PAD + 33}" y="{ly + 3}" font-size="9" fill="#333">'
                     f'<tspan font-weight="bold">{code}</tspan> — {name}</text>')

svg_parts.append('  </g>')

# ---- Shinkansen note ----
svg_parts.append(f'  <text x="{legend_x + LEGEND_PAD}" y="{legend_y + legend_h + 15}" '
                 f'font-size="8" fill="#888">★ = Shinkansen / OR connection</text>')

# Close SVG
svg_parts.append('</svg>')

# ============================================================
# Write SVG file
# ============================================================
svg_content = '\n'.join(svg_parts)
with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
    f.write(svg_content)

import os
file_size = os.path.getsize(OUTPUT_PATH)
print(f"\nSVG file written to: {OUTPUT_PATH}")
print(f"File size: {file_size:,} bytes ({file_size / 1024:.1f} KB)")
