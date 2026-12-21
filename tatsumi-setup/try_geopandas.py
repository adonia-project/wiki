import sys
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Try geopandas which should handle GeoPackage natively
try:
    import geopandas as gpd
    gdf = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO.gpkg', layer='00_OKAMI METRO')
    print(f'OKAMI METRO: {len(gdf)} rows')
    print(f'Columns: {list(gdf.columns)}')
    print(f'Geometry types: {gdf.geometry.type.unique()}')
    print(f'First row name: {gdf.iloc[0]["Name"]}')
    print(f'First geometry: {gdf.geometry.iloc[0]}')
    print(f'First geometry length: {gdf.geometry.iloc[0].length:.4f} degrees')
    print(f'First geometry coords: {len(list(gdf.geometry.iloc[0].coords))} points')
    print(f'First 5 coords: {list(gdf.geometry.iloc[0].coords)[:5]}')
except Exception as e:
    print(f'geopandas error: {e}')

# Try shapely from_wkb with full blob
try:
    import sqlite3
    from shapely import from_wkb
    conn = sqlite3.connect(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO.gpkg')
    cur = conn.cursor()
    cur.execute('SELECT geom FROM "00_OKAMI METRO" LIMIT 1')
    blob = cur.fetchone()[0]
    # Try full blob
    geom = from_wkb(blob)
    print(f'\nshapely from_wkb (full blob): {geom}')
    conn.close()
except Exception as e:
    print(f'shapely from_wkb (full blob) error: {e}')

# Try with GP header stripped but different offsets
try:
    import struct
    conn = sqlite3.connect(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO.gpkg')
    cur = conn.cursor()
    cur.execute('SELECT geom FROM "00_OKAMI METRO" LIMIT 1')
    blob = cur.fetchone()[0]

    # The GP header might be variable length
    # Standard GP header: 2 bytes magic + 1 byte major + 1 byte minor + 4 bytes SRID = 8 bytes
    # But if version is 0.3, maybe the SRID is encoded differently
    # Let's just try to find where the WKB starts by looking for byte 01 or 00 followed by a valid type

    print(f'\nSearching for valid WKB start...')
    for i in range(0, 20):
        b = blob[i]
        if b in (0, 1):
            # Check if next 4 bytes make a valid geometry type
            gt = struct.unpack('<I' if b == 1 else '>I', blob[i+1:i+5])[0]
            if gt in (1, 2, 3, 4, 5, 6, 7, 1001, 1002, 1003, 2001, 2002, 2003, 3001, 3002, 3003):
                print(f'  Found valid WKB at offset {i}: byte_order={b}, geom_type={gt}')
    conn.close()
except Exception as e:
    print(f'Search error: {e}')
