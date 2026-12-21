#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sqlite3
import struct
from shapely import wkb

conn = sqlite3.connect(r'B:\02_GIT CONNECTED\wiki\articles\00_OKAIKEN Main Archives\GIS Data\OKAIKEN_RIVERS_NAMED.gpkg')
cur = conn.cursor()
cur.execute('SELECT geom FROM OKAIKEN_RIVERS_NAMED LIMIT 1')
row = cur.fetchone()
geom_bytes = bytes(row[0])

magic = geom_bytes[0:2]
version = geom_bytes[2]
flags = geom_bytes[3]
print(f'Magic: {magic}')
print(f'Version: {version}')
print(f'Flags: {flags:08b} (0x{flags:02x})')

envelope_indicator = (flags >> 1) & 0x03
print(f'Envelope indicator: {envelope_indicator}')

header_size = 8
if envelope_indicator == 0:
    envelope_size = 0
elif envelope_indicator == 1:
    envelope_size = 32
elif envelope_indicator == 2:
    envelope_size = 48
elif envelope_indicator == 3:
    envelope_size = 48
else:
    envelope_size = 0

little_endian = (flags & 0x01) == 0
endian_str = 'little' if little_endian else 'big'
print(f'Byte order: {endian_str} endian')
print(f'Envelope size: {envelope_size} bytes')

wkb_start = header_size + envelope_size
wkb_data = geom_bytes[wkb_start:]
print(f'WKB starts at byte {wkb_start}, length {len(wkb_data)}')
print(f'WKB first 10 bytes hex: {wkb_data[:10].hex()}')

if little_endian:
    wkb_type = struct.unpack_from('<I', wkb_data, 0)[0]
else:
    wkb_type = struct.unpack_from('>I', wkb_data, 0)[0]
print(f'WKB type: {wkb_type}')

geom = wkb.loads(wkb_data)
print(f'Geometry type: {geom.geom_type}')
print(f'Bounds: {geom.bounds}')
conn.close()
