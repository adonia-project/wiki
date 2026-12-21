"""
Generate an SVG system map of the Okami Metro with municipal/prefectural borders and sea.

Data sources:
  - Metro stations: 00_OKAMI METRO STATIOND.gpkg
  - Metro lines:    00_OKAMI METRO.gpkg (layer='Pkami Metro')
  - Municipal borders: 00_MUNI FINAL/*.gpkg (prefectures OK-01, OK-09, OK-10, OK-11, OK-12)

Output:
  Okami Metro Map.svg
"""

import sys
import os
import math
import warnings

sys.stdout.reconfigure(encoding='utf-8')

import geopandas as gpd
import numpy as np
from shapely.geometry import box
from shapely.ops import unary_union
from collections import Counter

warnings.filterwarnings('ignore', category=UserWarning)

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
MAPS_DIR = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS'
METRO_DIR = os.path.join(MAPS_DIR, 'Train Line Names', 'Non OR Railways of Okaiken')
STATIONS_PATH = os.path.join(METRO_DIR, '00_OKAMI METRO STATIOND.gpkg')
LINES_PATH = os.path.join(METRO_DIR, '00_OKAMI METRO.gpkg')
MUNI_DIR = os.path.join(MAPS_DIR, '00_MUNI FINAL')
OUTPUT_PATH = os.path.join(METRO_DIR, 'Okami Metro Map.svg')

# Prefecture files that intersect the metro area
RELEVANT_PREFECTURES = ['OK-01', 'OK-09', 'OK-10', 'OK-11', 'OK-12']

# Line color overrides (from spec)
LINE_COLOR_OVERRIDES = {
    'M': '#9370DB',
    'T': '#f4a460',
    'A': '#32cd32',
    'C': '#009e60',
    'B': '#4169E1',
    'K': '#910f91',
    'N': '#ff0099',
    'I': '#d46f09',
    'S': '#ffd700',
    'D': '#663300',
    'H': '#dc143c',
    'G': '#008080',
    'P': '#71a7d8',
}

# SVG dimensions
SVG_W = 1200
SVG_H = 800
MARGIN = 40  # padding around the map content

# Colors
SEA_COLOR = '#b3d9ff'
LAND_COLOR = '#fefce8'  # very light beige
BORDER_COLOR = '#999999'
BORDER_WIDTH = 1.0
LINE_WIDTH = 3.5
LINE_OPACITY = 0.85
STATION_R = 2.5
INTERCHANGE_R = 5.0
STATION_FILL = '#ffffff'
STATION_STROKE = '#333333'
STATION_STROKE_WIDTH = 1.0
INTERCHANGE_STROKE = '#222222'
INTERCHANGE_STROKE_WIDTH = 1.5


# ---------------------------------------------------------------------------
# Coordinate projection helpers
# ---------------------------------------------------------------------------
def project_linear(lon, lat, lon_min, lat_min, lon_max, lat_max, w, h, margin):
    """Project lon/lat to SVG x/y using a simple linear equirectangular projection."""
    x_range = lon_max - lon_min
    y_range = lat_max - lat_min
    if x_range == 0:
        x_range = 1
    if y_range == 0:
        y_range = 1
    # Scale to fit within (w - 2*margin) x (h - 2*margin), preserving aspect ratio
    scale = min((w - 2 * margin) / x_range, (h - 2 * margin) / y_range)
    x = margin + (lon - lon_min) * scale
    # Flip y (SVG y goes down)
    y = margin + (lat_max - lat) * scale
    return x, y, scale


def coords_to_svg_point(lon, lat, lon_min, lat_min, lon_max, lat_max, w, h, margin):
    x, y, _ = project_linear(lon, lat, lon_min, lat_min, lon_max, lat_max, w, h, margin)
    return x, y


def geometry_to_path(geom, lon_min, lat_min, lon_max, lat_max, w, h, margin):
    """Convert a Shapely geometry (Polygon, MultiPolygon, LineString, MultiLineString) to SVG path data."""
    from shapely.geometry import (
        Polygon, MultiPolygon, LineString, MultiLineString, Point, MultiPoint
    )

    def pt(lon, lat):
        x, y = coords_to_svg_point(lon, lat, lon_min, lat_min, lon_max, lat_max, w, h, margin)
        return f'{x:.2f},{y:.2f}'

    def ring(coords):
        return ' '.join(pt(c[0], c[1]) for c in coords)

    def polygon(poly):
        exterior = 'M ' + ring(poly.exterior.coords) + ' Z'
        interiors = []
        for interior in poly.interiors:
            interiors.append('M ' + ring(interior.coords) + ' Z')
        return exterior + ' '.join(interiors)

    def line_string(ls):
        coords = list(ls.coords)
        if len(coords) < 2:
            return ''
        path = 'M ' + pt(coords[0][0], coords[0][1])
        for c in coords[1:]:
            path += ' L ' + pt(c[0], c[1])
        return path

    if geom.is_empty:
        return ''

    if isinstance(geom, Polygon):
        return polygon(geom)
    elif isinstance(geom, MultiPolygon):
        return ' '.join(polygon(p) for p in geom.geoms if not p.is_empty)
    elif isinstance(geom, LineString):
        return line_string(geom)
    elif isinstance(geom, MultiLineString):
        return ' '.join(line_string(ls) for ls in geom.geoms if not ls.is_empty)
    elif isinstance(geom, (Point, MultiPoint)):
        return ''
    else:
        return ''


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    print('=== Okami Metro SVG Generator ===')
    print()

    # --- Read metro lines ---
    print('Reading metro lines...')
    lines_gdf = gpd.read_file(LINES_PATH, layer='Pkami Metro')
    print(f'  {len(lines_gdf)} lines, CRS={lines_gdf.crs}')

    # --- Read metro stations ---
    print('Reading metro stations...')
    stations_gdf = gpd.read_file(STATIONS_PATH)
    print(f'  {len(stations_gdf)} stations, CRS={stations_gdf.crs}')

    # --- Read municipal borders ---
    print('Reading municipal borders...')
    borders_gdf = None
    try:
        border_parts = []
        for pref in RELEVANT_PREFECTURES:
            fpath = os.path.join(MUNI_DIR, f'{pref}.gpkg')
            if os.path.exists(fpath):
                gdf = gpd.read_file(fpath)
                print(f'  {pref}: {len(gdf)} municipalities, bounds={gdf.total_bounds}')
                border_parts.append(gdf)
            else:
                print(f'  {pref}: FILE NOT FOUND')
        if border_parts:
            borders_gdf = gpd.GeoDataFrame(
                pd_concat(border_parts),
                crs=border_parts[0].crs
            )
            print(f'  Total: {len(borders_gdf)} municipalities')
    except Exception as e:
        print(f'  WARNING: Could not read border data: {e}')
        borders_gdf = None

    # --- Compute coordinate bounds ---
    # Use metro data bounds as the primary extent, but expand to include nearby borders
    metro_bounds = lines_gdf.total_bounds  # [lon_min, lat_min, lon_max, lat_max]
    print(f'Metro bounds: {metro_bounds}')

    if borders_gdf is not None:
        # Expand bounds to include nearby borders (with some padding)
        border_bounds = borders_gdf.total_bounds
        # Use a union of bounds but centered on metro area with some padding
        pad_lon = (metro_bounds[2] - metro_bounds[0]) * 0.15
        pad_lat = (metro_bounds[3] - metro_bounds[1]) * 0.15
        lon_min = metro_bounds[0] - pad_lon
        lat_min = metro_bounds[1] - pad_lat
        lon_max = metro_bounds[2] + pad_lon
        lat_max = metro_bounds[3] + pad_lat
    else:
        pad_lon = (metro_bounds[2] - metro_bounds[0]) * 0.05
        pad_lat = (metro_bounds[3] - metro_bounds[1]) * 0.05
        lon_min = metro_bounds[0] - pad_lon
        lat_min = metro_bounds[1] - pad_lat
        lon_max = metro_bounds[2] + pad_lon
        lat_max = metro_bounds[3] + pad_lat

    print(f'Map extent: lon=[{lon_min:.4f}, {lon_max:.4f}], lat=[{lat_min:.4f}, {lat_max:.4f}]')

    # --- Identify interchange stations ---
    print('Identifying interchange stations...')
    coords = [(round(g.x, 4), round(g.y, 4)) for g in stations_gdf.geometry]
    coord_counts = Counter(coords)
    interchange_coords = {c for c in coord_counts if coord_counts[c] > 1}
    print(f'  {len(interchange_coords)} interchange locations')

    # --- Build line color map ---
    line_colors = {}
    line_names = {}
    for _, row in lines_gdf.iterrows():
        lc = row.get('letter code', None)
        if lc is None or (isinstance(lc, float) and math.isnan(lc)):
            continue
        lc = str(lc).strip()
        color = row.get('line_color', None)
        if lc in LINE_COLOR_OVERRIDES:
            color = LINE_COLOR_OVERRIDES[lc]
        line_colors[lc] = color
        name = row.get('Name', lc)
        line_names[lc] = name
    print(f'  Line colors: {line_colors}')
    print(f'  Line names: {line_names}')

    # --- Build SVG ---
    print('Building SVG...')

    # Project function for convenience
    def to_xy(lon, lat):
        return coords_to_svg_point(lon, lat, lon_min, lat_min, lon_max, lat_max, SVG_W, SVG_H, MARGIN)

    svg_parts = []
    svg_parts.append(f'<?xml version="1.0" encoding="UTF-8"?>')
    svg_parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {SVG_W} {SVG_H}" '
        f'width="{SVG_W}" height="{SVG_H}">'
    )

    # --- Definitions ---
    svg_parts.append('  <defs>')
    svg_parts.append('    <style>')
    svg_parts.append('      .station-label { font-family: sans-serif; font-size: 8px; fill: #333; }')
    svg_parts.append('      .legend-text { font-family: sans-serif; font-size: 11px; fill: #333; }')
    svg_parts.append('      .legend-title { font-family: sans-serif; font-size: 12px; font-weight: bold; fill: #333; }')
    svg_parts.append('      .map-title { font-family: sans-serif; font-size: 22px; font-weight: bold; fill: #222; }')
    svg_parts.append('      .map-subtitle { font-family: sans-serif; font-size: 10px; fill: #666; }')
    svg_parts.append('    </style>')
    svg_parts.append('  </defs>')

    # --- Background (sea) ---
    svg_parts.append(f'  <rect x="0" y="0" width="{SVG_W}" height="{SVG_H}" fill="{SEA_COLOR}"/>')

    # --- Land polygons (from municipal borders) ---
    if borders_gdf is not None:
        print('  Drawing land polygons...')
        # Clip borders to the map extent
        clip_box = box(lon_min, lat_min, lon_max, lat_max)
        clipped = borders_gdf.copy()
        clipped['geometry'] = borders_gdf.geometry.intersection(clip_box)

        # Draw individual municipality polygons (land)
        land_paths = []
        for _, row in clipped.iterrows():
            geom = row.geometry
            if geom is not None and not geom.is_empty:
                path = geometry_to_path(geom, lon_min, lat_min, lon_max, lat_max, SVG_W, SVG_H, MARGIN)
                if path:
                    land_paths.append(path)

        if land_paths:
            svg_parts.append('  <g id="land" fill="' + LAND_COLOR + '" stroke="none">')
            for p in land_paths:
                svg_parts.append(f'    <path d="{p}"/>')
            svg_parts.append('  </g>')

        # Draw municipal borders (thin gray lines)
        print('  Drawing municipal borders...')
        border_paths = []
        for _, row in clipped.iterrows():
            geom = row.geometry
            if geom is not None and not geom.is_empty:
                path = geometry_to_path(geom, lon_min, lat_min, lon_max, lat_max, SVG_W, SVG_H, MARGIN)
                if path:
                    border_paths.append(path)

        if border_paths:
            svg_parts.append(
                f'  <g id="borders" fill="none" stroke="{BORDER_COLOR}" '
                f'stroke-width="{BORDER_WIDTH}" stroke-linejoin="round" stroke-linecap="round">'
            )
            for p in border_paths:
                svg_parts.append(f'    <path d="{p}"/>')
            svg_parts.append('  </g>')

        # Draw prefecture borders (slightly thicker)
        # We can approximate prefecture borders by dissolving municipalities by prefecture
        # and drawing the boundaries of the dissolved polygons
        try:
            print('  Drawing prefecture borders...')
            pref_col = None
            for col in ['Okaiken_Prefectures_Table_ISO', 'Prefecture_Name', 'prefecture']:
                if col in clipped.columns:
                    pref_col = col
                    break
            if pref_col:
                dissolved = clipped.dissolve(by=pref_col)
                pref_paths = []
                for _, row in dissolved.iterrows():
                    geom = row.geometry
                    if geom is not None and not geom.is_empty:
                        path = geometry_to_path(geom, lon_min, lat_min, lon_max, lat_max, SVG_W, SVG_H, MARGIN)
                        if path:
                            pref_paths.append(path)
                if pref_paths:
                    svg_parts.append(
                        f'  <g id="prefecture-borders" fill="none" stroke="#666666" '
                        f'stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round">'
                    )
                    for p in pref_paths:
                        svg_parts.append(f'    <path d="{p}"/>')
                    svg_parts.append('  </g>')
        except Exception as e:
            print(f'    WARNING: Could not draw prefecture borders: {e}')
    else:
        # No border data — fill with white background
        svg_parts.append(f'  <rect x="0" y="0" width="{SVG_W}" height="{SVG_H}" fill="#ffffff"/>')

    # --- Metro lines ---
    print('  Drawing metro lines...')
    svg_parts.append(
        f'  <g id="metro-lines" fill="none" stroke-width="{LINE_WIDTH}" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity="{LINE_OPACITY}">'
    )
    for _, row in lines_gdf.iterrows():
        geom = row.geometry
        lc = row.get('letter code', None)
        if lc is None or (isinstance(lc, float) and math.isnan(lc)):
            continue
        lc = str(lc).strip()
        color = line_colors.get(lc, '#888888')
        if geom is not None and not geom.is_empty:
            path = geometry_to_path(geom, lon_min, lat_min, lon_max, lat_max, SVG_W, SVG_H, MARGIN)
            if path:
                svg_parts.append(f'    <path d="{path}" stroke="{color}"/>')
    svg_parts.append('  </g>')

    # --- Station markers ---
    print('  Drawing station markers...')
    svg_parts.append(f'  <g id="stations">')
    for _, row in stations_gdf.iterrows():
        geom = row.geometry
        if geom is None or geom.is_empty:
            continue
        coord_key = (round(geom.x, 4), round(geom.y, 4))
        is_interchange = coord_key in interchange_coords
        x, y = to_xy(geom.x, geom.y)
        if is_interchange:
            svg_parts.append(
                f'    <circle cx="{x:.2f}" cy="{y:.2f}" r="{INTERCHANGE_R}" '
                f'fill="{STATION_FILL}" stroke="{INTERCHANGE_STROKE}" '
                f'stroke-width="{INTERCHANGE_STROKE_WIDTH}"/>'
            )
        else:
            svg_parts.append(
                f'    <circle cx="{x:.2f}" cy="{y:.2f}" r="{STATION_R}" '
                f'fill="{STATION_FILL}" stroke="{STATION_STROKE}" '
                f'stroke-width="{STATION_STROKE_WIDTH}"/>'
            )
    svg_parts.append('  </g>')

    # --- Title ---
    svg_parts.append(
        f'  <text x="{SVG_W // 2}" y="30" text-anchor="middle" class="map-title">Okami Metro</text>'
    )
    svg_parts.append(
        f'  <text x="{SVG_W // 2}" y="46" text-anchor="middle" class="map-subtitle">System Map</text>'
    )

    # --- Legend ---
    print('  Drawing legend...')
    legend_x = SVG_W - 220
    legend_y = SVG_H - 240
    legend_w = 200
    legend_h = 220
    svg_parts.append(
        f'  <g id="legend">'
        f'<rect x="{legend_x}" y="{legend_y}" width="{legend_w}" height="{legend_h}" '
        f'fill="white" fill-opacity="0.9" stroke="#cccccc" stroke-width="1" rx="4" ry="4"/>'
    )
    svg_parts.append(
        f'    <text x="{legend_x + 10}" y="{legend_y + 20}" class="legend-title">Lines</text>'
    )

    # Sort legend entries by letter code
    sorted_codes = sorted(line_colors.keys())
    line_height = 14
    for i, lc in enumerate(sorted_codes):
        color = line_colors[lc]
        name = line_names.get(lc, lc)
        entry_y = legend_y + 35 + i * line_height
        svg_parts.append(
            f'    <line x1="{legend_x + 10}" y1="{entry_y}" x2="{legend_x + 35}" y2="{entry_y}" '
            f'stroke="{color}" stroke-width="{LINE_WIDTH}" stroke-linecap="round" opacity="{LINE_OPACITY}"/>'
        )
        svg_parts.append(
            f'    <text x="{legend_x + 42}" y="{entry_y + 3}" class="legend-text">'
            f'<tspan font-weight="bold">{lc}</tspan> — {name}</text>'
        )

    svg_parts.append('  </g>')

    # --- Scale indicator ---
    # Compute approximate scale
    _, _, scale = project_linear(lon_min, lat_min, lon_min, lat_min, lon_max, lat_max, SVG_W, SVG_H, MARGIN)
    # 1 degree lon ~ 111 km at equator, but at lat ~-16.7 it's about 111 * cos(16.7) ~ 106.5 km
    km_per_degree = 111 * math.cos(math.radians(abs((lat_min + lat_max) / 2)))
    # Scale bar: show 5 km
    scale_bar_km = 5
    scale_bar_px = scale_bar_km * 1000 / (km_per_degree * scale)
    scale_bar_x = MARGIN
    scale_bar_y = SVG_H - 20
    svg_parts.append(
        f'  <g id="scale-bar">'
        f'<line x1="{scale_bar_x}" y1="{scale_bar_y}" x2="{scale_bar_x + scale_bar_px:.1f}" y2="{scale_bar_y}" '
        f'stroke="#333" stroke-width="2"/>'
        f'<line x1="{scale_bar_x}" y1="{scale_bar_y - 4}" x2="{scale_bar_x}" y2="{scale_bar_y + 4}" '
        f'stroke="#333" stroke-width="2"/>'
        f'<line x1="{scale_bar_x + scale_bar_px:.1f}" y1="{scale_bar_y - 4}" '
        f'x2="{scale_bar_x + scale_bar_px:.1f}" y2="{scale_bar_y + 4}" stroke="#333" stroke-width="2"/>'
        f'<text x="{scale_bar_x + scale_bar_px / 2:.1f}" y="{scale_bar_y - 6}" '
        f'text-anchor="middle" class="legend-text">{scale_bar_km} km</text>'
        f'  </g>'
    )

    # --- North arrow ---
    na_x = SVG_W - 30
    na_y = 50
    svg_parts.append(
        f'  <g id="north-arrow">'
        f'<polygon points="{na_x},{na_y - 12} {na_x - 6},{na_y + 4} {na_x},{na_y} {na_x + 6},{na_y + 4}" '
        f'fill="#333" stroke="none"/>'
        f'<text x="{na_x}" y="{na_y + 18}" text-anchor="middle" class="legend-text" font-size="9">N</text>'
        f'  </g>'
    )

    # --- Close SVG ---
    svg_parts.append('</svg>')

    svg_content = '\n'.join(svg_parts)

    # --- Write output ---
    print(f'Writing SVG to: {OUTPUT_PATH}')
    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        f.write(svg_content)

    file_size = os.path.getsize(OUTPUT_PATH)
    print(f'SVG file size: {file_size:,} bytes ({file_size / 1024:.1f} KB)')
    print()
    print('Done!')


def pd_concat(dfs):
    """Concatenate GeoDataFrames without requiring pandas import at top level."""
    import pandas as pd
    return pd.concat(dfs, ignore_index=True)


if __name__ == '__main__':
    main()
