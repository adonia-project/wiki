import sqlite3, sys, struct
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Check the first few bytes of the geometry blob
conn = sqlite3.connect(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO.gpkg')
cur = conn.cursor()
cur.execute('SELECT "letter code", geom FROM "00_OKAMI METRO" LIMIT 1')
row = cur.fetchone()
code, blob = row
print(f'Line: {code}')
print(f'Blob size: {len(blob)} bytes')
print(f'First 20 bytes (hex): {blob[:20].hex()}')

# GeoPackage WKB format:
# GP magic (2 bytes): "GP" = 0x4750
# Version (2 bytes): 0x0001
# SRID (4 bytes): little-endian
# Then standard WKB

# Check if it starts with GP
if blob[:2] == b'GP':
    print('Starts with GP magic')
    version = struct.unpack('<H', blob[2:4])[0]
    srid = struct.unpack('<I', blob[4:8])[0]
    print(f'Version: {version}, SRID: {srid}')
    wkb = blob[8:]
    print(f'WKB first 10 bytes (hex): {wkb[:10].hex()}')
    # Standard WKB: byte order (01=little endian) + type (4 bytes) + coords
    byte_order = wkb[0]
    geom_type = struct.unpack('<I', wkb[1:5])[0] if byte_order == 1 else struct.unpack('>I', wkb[1:5])[0]
    print(f'Byte order: {byte_order}, Geometry type: {geom_type} (2=LineString)')
else:
    print(f'Does not start with GP. First 2 bytes: {blob[:2].hex()}')
    # Try standard WKB directly
    wkb = blob
    byte_order = wkb[0]
    geom_type = struct.unpack('<I', wkb[1:5])[0] if byte_order == 1 else struct.unpack('>I', wkb[1:5])[0]
    print(f'Byte order: {byte_order}, Geometry type: {geom_type}')

conn.close()
