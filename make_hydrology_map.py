#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Create a hydrology map of Okaiken from rivers and lakes GPKG data."""
import sqlite3
import struct
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from shapely import wkb
from shapely.geometry import LineString, MultiLineString, Polygon, MultiPolygon, Point
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

GIS_DIR = r"B:\02_GIT CONNECTED\wiki\articles\00_OKAIKEN Main Archives\GIS Data"
BORDER_DIR = r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\map_data\prefecture_borders"
OUTPUT = r"B:\02_GIT CONNECTED\wiki\articles\00_OKAIKEN Main Archives\GIS Data\Okaiken_hydrology_map.png"


def parse_gpkg_geom(geom_bytes):
    """Parse GeoPackage binary geometry to shapely geometry."""
    if geom_bytes is None:
        return None
    geom_bytes = bytes(geom_bytes)
    magic = geom_bytes[0:2]
    if magic != b'GP':
        # Try standard WKB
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
    """Read all features from a GPKG file."""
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


def plot_geometry(ax, geom, **kwargs):
    """Plot a shapely geometry on matplotlib axis."""
    if geom is None:
        return
    if geom.geom_type == 'LineString':
        xs, ys = geom.xy
        ax.plot(xs, ys, **kwargs)
    elif geom.geom_type == 'MultiLineString':
        for line in geom.geoms:
            xs, ys = line.xy
            ax.plot(xs, ys, **kwargs)
    elif geom.geom_type in ('Polygon',):
        xs, ys = geom.exterior.xy
        ax.fill(xs, ys, **kwargs)
    elif geom.geom_type == 'MultiPolygon':
        for poly in geom.geoms:
            xs, ys = poly.exterior.xy
            ax.fill(xs, ys, **kwargs)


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

# Create figure
fig, ax = plt.subplots(1, 1, figsize=(16, 20), dpi=150)
fig.patch.set_facecolor('#f8f6f0')
ax.set_facecolor('#f0ede5')

# Plot prefecture borders
print("Plotting borders...")
for border in all_borders:
    geom = border.get('geometry')
    if geom is None:
        continue
    if geom.geom_type in ('Polygon', 'MultiPolygon'):
        plot_geometry(ax, geom, color='#d4d0c8', linewidth=0.4, zorder=1, fill=False)
        # Plot boundary
        if geom.geom_type == 'Polygon':
            xs, ys = geom.exterior.xy
            ax.plot(xs, ys, color='#d4d0c8', linewidth=0.4, zorder=1)
        elif geom.geom_type == 'MultiPolygon':
            for poly in geom.geoms:
                xs, ys = poly.exterior.xy
                ax.plot(xs, ys, color='#d4d0c8', linewidth=0.4, zorder=1)
    else:
        plot_geometry(ax, geom, color='#d4d0c8', linewidth=0.4, zorder=1)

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
        lw, color = 1.2, '#2a7fb8'
    elif length_km >= 50:
        lw, color = 0.9, '#3a9fde'
    elif length_km >= 20:
        lw, color = 0.6, '#5ab8e8'
    else:
        lw, color = 0.35, '#7fd0f0'
    plot_geometry(ax, geom, color=color, linewidth=lw, zorder=2, alpha=0.85)

# Plot lakes
print("Plotting lakes...")
for lake in lakes:
    geom = lake.get('geometry')
    if geom is None:
        continue
    plot_geometry(ax, geom, color='#4a9fde', edgecolor='#2a7fb8', linewidth=0.3, alpha=0.7, zorder=3)

# Label largest lakes
print("Labelling large lakes...")
sorted_lakes = sorted(lakes, key=lambda x: x.get('area_km2') or 0, reverse=True)
for lake in sorted_lakes[:5]:
    geom = lake.get('geometry')
    if geom is None:
        continue
    name = lake.get('name', '')
    area = lake.get('area_km2', 0) or 0
    centroid = geom.centroid
    fontsize = 10 if area > 10 else 7
    ax.annotate(f"{name}\n({area:.1f} km2)",
                xy=(centroid.x, centroid.y),
                fontsize=fontsize, fontweight='bold', color='#1a4a7a',
                ha='center', va='center', zorder=5,
                bbox=dict(boxstyle='round,pad=0.2', facecolor='white', alpha=0.7, edgecolor='none'))

# Label longest rivers
print("Labelling major rivers...")
sorted_rivers = sorted(rivers, key=lambda x: x.get('length_km') or 0, reverse=True)
for river in sorted_rivers[:8]:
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
    mid_idx = len(coords) // 2
    mid_x, mid_y = coords[mid_idx]
    ax.annotate(name, xy=(mid_x, mid_y),
                fontsize=5.5, color='#1a5a8a',
                ha='center', va='center', zorder=5,
                bbox=dict(boxstyle='round,pad=0.15', facecolor='white', alpha=0.6, edgecolor='none'))

# Island labels (approximate centroids in Robinson coords)
# Get bounds from all data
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
        all_y.extend([b[1], b[3]])

x_min, x_max = min(all_x), max(all_x)
y_min, y_max = min(all_y), max(all_y)
x_range = x_max - x_min
y_range = y_max - y_min

# Island labels - approximate positions based on data extent
island_labels = {
    'YAGIKOSHU': (x_min + x_range * 0.35, y_min + y_range * 0.35),
    'HARUJIMA': (x_min + x_range * 0.70, y_min + y_range * 0.80),
    'ISHIJIMA': (x_min + x_range * 0.55, y_min + y_range * 0.60),
}
for name, (lx, ly) in island_labels.items():
    ax.text(lx, ly, name, fontsize=14, fontweight='bold', color='#8a8a8a',
            ha='center', va='center', alpha=0.4, zorder=4, style='italic')

# Legend
legend_elements = [
    Patch(facecolor='#4a9fde', edgecolor='#2a7fb8', alpha=0.7, label='Lakes'),
    plt.Line2D([0], [0], color='#2a7fb8', linewidth=1.2, label='Major rivers (>=80 km)'),
    plt.Line2D([0], [0], color='#3a9fde', linewidth=0.9, label='Rivers (50-80 km)'),
    plt.Line2D([0], [0], color='#5ab8e8', linewidth=0.6, label='Rivers (20-50 km)'),
    plt.Line2D([0], [0], color='#7fd0f0', linewidth=0.35, label='Rivers (<20 km)'),
    plt.Line2D([0], [0], color='#d4d0c8', linewidth=0.4, label='Prefecture borders'),
]
ax.legend(handles=legend_elements, loc='lower left', fontsize=8, framealpha=0.8)

# Title
ax.set_title('Hydrology of Okaiken', fontsize=18, fontweight='bold', pad=20, color='#333333')
ax.text(0.5, 1.01, '354 named rivers - 231 named lakes - 877 km2 total lake surface',
        transform=ax.transAxes, fontsize=9, ha='center', color='#666666')

ax.set_xlabel('')
ax.set_ylabel('')
ax.set_xticks([])
ax.set_yticks([])
for spine in ax.spines.values():
    spine.set_visible(False)

ax.set_aspect('equal')
ax.autoscale_view()

plt.tight_layout()
plt.savefig(OUTPUT, dpi=150, bbox_inches='tight', facecolor=fig.get_facecolor())
plt.close()
print(f"\nMap saved to: {OUTPUT}")
print(f"File size: {os.path.getsize(OUTPUT) / 1024:.0f} KB")
