#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Create an SVG hydrology map of Okaiken from rivers and lakes GPKG data."""
import sqlite3
import struct
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from shapely import wkb
from shapely.ops import unary_union
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

GIS_DIR = r"B:\02_GIT CONNECTED\wiki\articles\00_OKAIKEN Main Archives\GIS Data"
BORDER_DIR = r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\map_data\prefecture_borders"
OUTPUT_PNG = r"B:\02_GIT CONNECTED\wiki\articles\00_OKAIKEN Main Archives\GIS Data\Okaiken_hydrology_map.png"
OUTPUT_SVG = r"B:\02_GIT CONNECTED\wiki\articles\00_OKAIKEN Main Archives\GIS Data\Okaiken_hydrology_map.svg"


def parse_gpkg_geom(geom_bytes):
    if geom_bytes is None:
        return None
    geom_bytes = bytes(geom_bytes)
    magic = geom_bytes[0:2]
    if magic != b'GP':
        return wkb.loads(geom_bytes)
    flags = geom_bytes[3]
    envelope_indicator = (flags >> 1) & 0x03
    header_size = 8
    if envelope_indicator == 0:
        envelope_size = 0
    elif envelope_indicator == 1:
        envelope_size = 32
    elif envelope_indicator in (2, 3):
        envelope_size = 48
    else:
        envelope_size = 0
    wkb_start = header_size + envelope_size
    wkb_data = geom_bytes[wkb_start:]
    return wkb.loads(wkb_data)


def read_gpkg(path, table_name=None):
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    if table_name is None:
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'gpkg_%' AND name NOT LIKE 'sqlite_%' AND name NOT LIKE 'rtree_%'")
        tables = [r[0] for r in cur.fetchall()]
        table_name = tables[0] if tables else None
    cur.execute(f"SELECT * FROM [{table_name}]")
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    conn.close()
    features = []
    for row in rows:
        record = dict(zip(cols, row))
        geom = parse_gpkg_geom(record.get('geom'))
        record['geometry'] = geom
        features.append(record)
    return features


print("Loading rivers...")
rivers = read_gpkg(f"{GIS_DIR}\\OKAIKEN_RIVERS_NAMED.gpkg")
print(f"  {len(rivers)} rivers loaded")

print("Loading lakes...")
lakes = read_gpkg(f"{GIS_DIR}\\OKAIKEN_LAKES_NAMED.gpkg")
print(f"  {len(lakes)} lakes loaded")

print("Loading prefecture borders...")
border_files = [f for f in os.listdir(BORDER_DIR) if f.endswith('.gpkg')]
all_borders = []
for bf in sorted(border_files):
    try:
        feats = read_gpkg(os.path.join(BORDER_DIR, bf))
        all_borders.extend(feats)
    except Exception as e:
        print(f"  Skip {bf}: {e}")
print(f"  {len(all_borders)} border features loaded")

# Build unified land polygon and island centroids
print("Building land mask...")
land_geoms = [f['geometry'] for f in all_borders if f.get('geometry') is not None]
land_union = unary_union(land_geoms) if land_geoms else None

island_polygons = {}
for border in all_borders:
    # Try several possible column names for island
    pref_island = None
    for key in ('Okaiken_Prefectures_Table_Major_Island', 'Major_Island', 'pref_island', 'island'):
        if key in border:
            pref_island = border[key]
            break
    if pref_island is None:
        continue
    if pref_island not in island_polygons:
        island_polygons[pref_island] = []
    geom = border.get('geometry')
    if geom is not None:
        island_polygons[pref_island].append(geom)

island_centroids = {}
for island_name, geoms in island_polygons.items():
    if not geoms:
        continue
    union = unary_union(geoms)
    if union.is_empty:
        continue
    island_centroids[island_name] = union.centroid

# Data bounds
all_x = []
all_y = []
for r in rivers:
    if r.get('geometry'):
        b = r['geometry'].bounds
        all_x.extend([b[0], b[2]])
        all_y.extend([b[1], b[3]])
for l in lakes:
    if l.get('geometry'):
        b = l['geometry'].bounds
        all_x.extend([b[0], b[2]])
all_y = [y for y in all_y if y is not None]
all_x = [x for x in all_x if x is not None]

x_min, x_max = min(all_x), max(all_x)
y_min, y_max = min(all_y), max(all_y)
x_margin = (x_max - x_min) * 0.06
y_margin = (y_max - y_min) * 0.06
xlim = (x_min - x_margin, x_max + x_margin)
ylim = (y_min - y_margin, y_max + y_margin)

# Figure - landscape
fig, ax = plt.subplots(1, 1, figsize=(24, 16), dpi=150)
fig.patch.set_facecolor('#a6cee3')
ax.set_facecolor('#a6cee3')
ax.set_xlim(xlim)
ax.set_ylim(ylim)

# Fill land
def plot_geometry_fill(ax, geom, **kwargs):
    if geom is None:
        return
    if geom.geom_type == 'Polygon':
        xs, ys = geom.exterior.xy
        ax.fill(xs, ys, **kwargs)
    elif geom.geom_type == 'MultiPolygon':
        for poly in geom.geoms:
            xs, ys = poly.exterior.xy
            ax.fill(xs, ys, **kwargs)

if land_union is not None:
    plot_geometry_fill(ax, land_union, color='#f5f0e1', alpha=1.0, zorder=1)

# Plot borders
print("Plotting borders...")
for border in all_borders:
    geom = border.get('geometry')
    if geom is None:
        continue
    if geom.geom_type == 'Polygon':
        xs, ys = geom.exterior.xy
        ax.plot(xs, ys, color='#c4c0b0', linewidth=0.3, zorder=2)
    elif geom.geom_type == 'MultiPolygon':
        for poly in geom.geoms:
            xs, ys = poly.exterior.xy
            ax.plot(xs, ys, color='#c4c0b0', linewidth=0.3, zorder=2)

# Plot rivers
print("Plotting rivers...")
for river in rivers:
    geom = river.get('geometry')
    if geom is None:
        continue
    length_km = river.get('length_km')
    if length_km is None or (isinstance(length_km, float) and np.isnan(length_km)):
        length_km = 0
    if length_km >= 80:
        lw, color = 1.6, '#1d5aa0'
    elif length_km >= 50:
        lw, color = 1.1, '#3182bd'
    elif length_km >= 20:
        lw, color = 0.7, '#5ba3d0'
    else:
        lw, color = 0.4, '#9ecae1'
    if geom.geom_type == 'LineString':
        xs, ys = geom.xy
        ax.plot(xs, ys, color=color, linewidth=lw, zorder=3, solid_capstyle='round')
    elif geom.geom_type == 'MultiLineString':
        for line in geom.geoms:
            xs, ys = line.xy
            ax.plot(xs, ys, color=color, linewidth=lw, zorder=3, solid_capstyle='round')

# Plot lakes
print("Plotting lakes...")
for lake in lakes:
    geom = lake.get('geometry')
    if geom is None:
        continue
    if geom.geom_type == 'Polygon':
        xs, ys = geom.exterior.xy
        ax.fill(xs, ys, color='#4292c6', alpha=0.9, zorder=4)
        ax.plot(xs, ys, color='#2171b5', linewidth=0.25, zorder=4)
    elif geom.geom_type == 'MultiPolygon':
        for poly in geom.geoms:
            xs, ys = poly.exterior.xy
            ax.fill(xs, ys, color='#4292c6', alpha=0.9, zorder=4)
            ax.plot(xs, ys, color='#2171b5', linewidth=0.25, zorder=4)

# Island labels - place in open water with explicit offsets
print("Labelling islands...")
# Island labels - place in open water, no leader lines
print("Labelling islands...")
island_label_offsets = {
    'Yagikoshu': (-80000, -30000),   # left of main island
    'Harujima': (-100000, 10000),    # left of western island
    'Ishijima': (45000, 0),          # right of middle island
}
for island_name, centroid in island_centroids.items():
    if island_name in ('Yagikoshu', 'Harujima', 'Ishijima'):
        dx, dy = island_label_offsets.get(island_name, (0, 0))
        ax.text(centroid.x + dx, centroid.y + dy, island_name.upper(),
                fontsize=18, fontweight='bold', color='#333333',
                ha='center', va='center', zorder=5,
                bbox=dict(boxstyle='round,pad=0.4', facecolor='#ffffff', alpha=0.85, edgecolor='#666666', linewidth=0.7))

# Lake labels - top 6 largest, avoiding the very dense cluster around Shinano-ko
print("Labelling large lakes...")
sorted_lakes = sorted(lakes, key=lambda x: x.get('area_km2') or 0, reverse=True)
# Lake labels - top 5 largest, with generous offsets to avoid overlap
print("Labelling large lakes...")
sorted_lakes = sorted(lakes, key=lambda x: x.get('area_km2') or 0, reverse=True)
labelled_lakes = sorted_lakes[:5]
lake_offsets = {
    'Shinano-ko': (0, 0),
    'Kiritoratoge-ko': (12000, 4000),
    'Hisaruyama-ko': (25000, 0),
    'Mizuno-ko': (-35000, -20000),
    'Shirookamidake-ko': (35000, -18000),
}
for lake in labelled_lakes:
    geom = lake.get('geometry')
    if geom is None:
        continue
    name = lake.get('name', '')
    area = lake.get('area_km2', 0) or 0
    centroid = geom.centroid
    fontsize = 11 if area > 50 else 8
    label = f"{name}\n({area:.1f} km²)"
    offset = lake_offsets.get(name, (0, 0))
    ax.text(centroid.x + offset[0], centroid.y + offset[1], label,
            fontsize=fontsize, fontweight='bold', color='#08306b',
            ha='center', va='center', zorder=6,
            bbox=dict(boxstyle='round,pad=0.25', facecolor='white', alpha=0.85, edgecolor='none'))

# River labels - longest rivers, with offsets to avoid overlap
print("Labelling major rivers...")
sorted_rivers = sorted(rivers, key=lambda x: x.get('length_km') or 0, reverse=True)
labelled_rivers = sorted_rivers[:8]
river_offsets = {
    'Nakagawa': (20000, 0),
    'Nagato-gawa': (18000, -8000),
    'Nagayama-gawa': (18000, -8000),
    'Mito-gawa': (15000, 8000),
    'Hayakawa': (18000, 0),
    'Rantsubaki-gawa': (15000, 0),
    'Kasumiyuzu-gawa': (20000, 8000),
    'Shirokuma-gawa': (-15000, 0),
}
for i, river in enumerate(labelled_rivers):
    geom = river.get('geometry')
    if geom is None:
        continue
    name = river.get('name', '')
    if geom.geom_type == 'LineString':
        coords = list(geom.coords)
    elif geom.geom_type == 'MultiLineString':
        coords = list(geom.geoms[0].coords)
    else:
        continue
    idx = int(len(coords) * 0.5)
    idx = max(0, min(idx, len(coords) - 1))
    mid_x, mid_y = coords[idx]
    offset = river_offsets.get(name, (0, 0))
    ax.text(mid_x + offset[0], mid_y + offset[1], name,
            fontsize=8, color='#08519c',
            ha='center', va='center', zorder=6,
            bbox=dict(boxstyle='round,pad=0.15', facecolor='white', alpha=0.75, edgecolor='none'))

# Title
ax.set_title('Hydrology of Okaiken', fontsize=22, fontweight='bold', pad=15, color='#1a1a1a')
ax.text(0.5, 0.98, '354 named rivers · 231 named lakes · 877 km² total lake surface',
        transform=ax.transAxes, fontsize=11, ha='center', va='top', color='#3a3a3a')

# Legend
legend_elements = [
    Patch(facecolor='#4292c6', edgecolor='#2171b5', alpha=0.9, label='Lakes'),
    plt.Line2D([0], [0], color='#1d5aa0', linewidth=1.6, label='Major rivers (≥80 km)'),
    plt.Line2D([0], [0], color='#3182bd', linewidth=1.1, label='Rivers (50–80 km)'),
    plt.Line2D([0], [0], color='#5ba3d0', linewidth=0.7, label='Rivers (20–50 km)'),
    plt.Line2D([0], [0], color='#9ecae1', linewidth=0.4, label='Rivers (<20 km)'),
    Patch(facecolor='#f5f0e1', edgecolor='#c4c0b0', alpha=1.0, label='Land'),
]
ax.legend(handles=legend_elements, loc='lower right', fontsize=10, framealpha=0.95,
          facecolor='white', edgecolor='#aaaaaa')

# Clean axes
ax.set_xlabel('')
ax.set_ylabel('')
ax.set_xticks([])
ax.set_yticks([])
for spine in ax.spines.values():
    spine.set_visible(False)
ax.set_aspect('equal')

plt.tight_layout()
plt.savefig(OUTPUT_SVG, format='svg', dpi=150, bbox_inches='tight', facecolor=fig.get_facecolor())
plt.savefig(OUTPUT_PNG, format='png', dpi=150, bbox_inches='tight', facecolor=fig.get_facecolor())
plt.close()

print(f"\nSVG saved to: {OUTPUT_SVG}")
print(f"PNG saved to: {OUTPUT_PNG}")
print(f"SVG size: {os.path.getsize(OUTPUT_SVG) / 1024:.0f} KB")
print(f"PNG size: {os.path.getsize(OUTPUT_PNG) / 1024:.0f} KB")
