#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract all lake data sorted by area for wiki article generation."""
import sqlite3
import sys

sys.stdout.reconfigure(encoding='utf-8')

GIS_DIR = r"B:\02_GIT CONNECTED\wiki\articles\00_OKAIKEN Main Archives\GIS Data"

conn = sqlite3.connect(f"{GIS_DIR}\\OKAIKEN_LAKES_NAMED.gpkg")
cur = conn.cursor()

cur.execute("""
    SELECT name, kanji, meaning, area_km2, max_depth_m, min_elev_m, max_elev_m,
           pref_name, pref_region, pref_island, nearest_peak, nearest_city
    FROM OKAIKEN_LAKES_NAMED
    ORDER BY area_km2 DESC
""")
lakes = cur.fetchall()
conn.close()

print(f"TOTAL LAKES: {len(lakes)}")
print(f"\nTOP 30 LAKES:")
for i, l in enumerate(lakes[:30], 1):
    name, kanji, meaning, area, depth, min_elev, max_elev, pref, region, island, peak, city = l
    print(f"  {i:2d}. {name} ({kanji}) — {area:.3f} km² | depth {depth:.1f}m | {pref} | {region}, {island} | near {city}")

# By island
islands = {}
for l in lakes:
    isl = l[9]
    islands[isl] = islands.get(isl, 0) + 1
print(f"\nBy island: {islands}")

# Total area per island
island_areas = {}
for l in lakes:
    isl = l[9]
    area = l[3] or 0
    island_areas[isl] = island_areas.get(isl, 0) + area
print(f"Total area by island: {island_areas}")
