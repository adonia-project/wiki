#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sqlite3
from shapely import wkb
from shapely.ops import unary_union


def parse_gpkg_geom(geom_bytes):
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
    else:
        envelope_size = 48
    wkb_start = header_size + envelope_size
    return wkb.loads(geom_bytes[wkb_start:])


def read_gpkg(path):
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'gpkg_%' AND name NOT LIKE 'sqlite_%' AND name NOT LIKE 'rtree_%'")
    table = cur.fetchone()[0]
    cur.execute(f"SELECT * FROM [{table}]")
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    conn.close()
    feats = []
    for row in rows:
        r = dict(zip(cols, row))
        r['geometry'] = parse_gpkg_geom(r['geom'])
        feats.append(r)
    return feats


borders = read_gpkg(r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\map_data\prefecture_borders\Okaiken_Prefectures_Table_ISO_OK-01.gpkg")
island_geoms = {}
for f in borders:
    isl = f.get('pref_island')
    if isl:
        if isl not in island_geoms:
            island_geoms[isl] = []
        island_geoms[isl].append(f['geometry'])
for isl, geoms in island_geoms.items():
    union = unary_union(geoms)
    print(f"{isl}: centroid {union.centroid}, bounds {union.bounds}")
