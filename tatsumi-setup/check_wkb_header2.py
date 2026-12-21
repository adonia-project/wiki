import sqlite3, sys, struct
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

conn = sqlite3.connect(f'{base}\\Non OR Railways of Okaiken\\Metro Lines.gpkg')
cur = conn.cursor()

# Check the old Metro Lines.gpkg which might have simpler format
cur.execute('SELECT Name, geometry FROM "Metro Lines" LIMIT 1')
row = cur.fetchone()
name, blob = row
print(f'=== Metro Lines.gpkg - {name} ===')
print(f'Blob size: {len(blob)}')
print(f'First 40 bytes hex: {blob[:40].hex()}')

if blob[:2] == b'GP':
    print('GP magic detected')
    # Try different header sizes
    for skip in [8, 12, 16]:
        wkb = blob[skip:]
        bo = wkb[0]
        if bo in (0, 1):
            gt = struct.unpack('<I' if bo == 1 else '>I', wkb[1:5])[0]
            if gt in (2, 3, 2002, 2003):  # LineString types
                print(f'  skip={skip}: byte_order={bo}, geom_type={gt} — VALID')
                break
            else:
                print(f'  skip={skip}: byte_order={bo}, geom_type={gt} — invalid type')
        else:
            print(f'  skip={skip}: byte_order={bo} — not valid')
conn.close()

# Also check the new one
conn = sqlite3.connect(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO.gpkg')
cur = conn.cursor()
cur.execute('SELECT "letter code", geom FROM "00_OKAMI METRO" LIMIT 1')
row = cur.fetchone()
name, blob = row
print(f'\n=== 00_OKAMI METRO - {name} ===')
print(f'Blob size: {len(blob)}')
print(f'First 40 bytes hex: {blob[:40].hex()}')

if blob[:2] == b'GP':
    print('GP magic detected')
    for skip in [8, 12, 16]:
        wkb = blob[skip:]
        bo = wkb[0]
        if bo in (0, 1):
            gt = struct.unpack('<I' if bo == 1 else '>I', wkb[1:5])[0]
            if gt in (2, 3, 2002, 2003):
                print(f'  skip={skip}: byte_order={bo}, geom_type={gt} — VALID')
                break
            else:
                print(f'  skip={skip}: byte_order={bo}, geom_type={gt} — invalid type')
        else:
            print(f'  skip={skip}: byte_order={bo} — not valid')
conn.close()

# Check OR
conn = sqlite3.connect(f'{base}\\OR Railways\\Okami City Netwrok.gpkg')
cur = conn.cursor()
cur.execute('SELECT "Line Name", geometry FROM "Okami City Netwrok" LIMIT 1')
row = cur.fetchone()
name, blob = row
print(f'\n=== OR Okami City Network - {name} ===')
print(f'Blob size: {len(blob)}')
print(f'First 40 bytes hex: {blob[:40].hex()}')

if blob[:2] == b'GP':
    print('GP magic detected')
    for skip in [8, 12, 16]:
        wkb = blob[skip:]
        bo = wkb[0]
        if bo in (0, 1):
            gt = struct.unpack('<I' if bo == 1 else '>I', wkb[1:5])[0]
            if gt in (2, 3, 2002, 2003):
                print(f'  skip={skip}: byte_order={bo}, geom_type={gt} — VALID')
                break
            else:
                print(f'  skip={skip}: byte_order={bo}, geom_type={gt} — invalid type')
        else:
            print(f'  skip={skip}: byte_order={bo} — not valid')
conn.close()

# Check Private
conn = sqlite3.connect(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS.gpkg')
cur = conn.cursor()
cur.execute('SELECT line_name, geometry FROM "01_OKAMI PRIVATE RAILWAYS" LIMIT 1')
row = cur.fetchone()
name, blob = row
print(f'\n=== Private - {name} ===')
print(f'Blob size: {len(blob)}')
print(f'First 40 bytes hex: {blob[:40].hex()}')

if blob[:2] == b'GP':
    print('GP magic detected')
    for skip in [8, 12, 16]:
        wkb = blob[skip:]
        bo = wkb[0]
        if bo in (0, 1):
            gt = struct.unpack('<I' if bo == 1 else '>I', wkb[1:5])[0]
            if gt in (2, 3, 2002, 2003):
                print(f'  skip={skip}: byte_order={bo}, geom_type={gt} — VALID')
                break
            else:
                print(f'  skip={skip}: byte_order={bo}, geom_type={gt} — invalid type')
        else:
            print(f'  skip={skip}: byte_order={bo} — not valid')
conn.close()
