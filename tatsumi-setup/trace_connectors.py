import geopandas as gpd
import sys, math
from shapely.geometry import Point
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Load all line geometries
or_lines = gpd.read_file(base + r'\OR Railways\Okami City Netwrok.gpkg')
metro_lines = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg', layer='00_OKAMI METRO')
priv_lines = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS.gpkg', layer='01_OKAMI PRIVATE RAILWAYS')

# Build all lines list
all_lines = []
for _, row in or_lines.iterrows():
    all_lines.append({'name': str(row.get('Line Name', '')).strip(), 'system': 'OR', 'geometry': row.geometry})
for _, row in metro_lines.iterrows():
    all_lines.append({'name': str(row.get('Name', '')).strip(), 'system': 'Metro', 'geometry': row.geometry})
for _, row in priv_lines.iterrows():
    all_lines.append({'name': str(row.get('line_name', '')).strip(), 'system': 'Private', 'geometry': row.geometry})

# ============================================================
# 1. FIND ALL CONNECTOR / LINK / CONNECTING LINES
# ============================================================
print("=== ALL CONNECTOR / LINK LINES ===\n")

connectors = []
for l in all_lines:
    name_lower = l['name'].lower()
    if 'connector' in name_lower or 'link' in name_lower or 'connecting' in name_lower:
        connectors.append(l)
        print(f"  [{l['system']:>7s}] {l['name']}")
        print(f"    Length: {l['geometry'].length:.4f} deg")

# ============================================================
# 2. FOR EACH CONNECTOR, FIND WHAT LINES IT CONNECTS
#    (using geometric intersection — which lines does it touch?)
# ============================================================
print("\n=== CONNECTOR LINE JUNCTIONS ===\n")

for conn in connectors:
    print(f"\n  {conn['name']} [{conn['system']}]")
    junctions = []
    for other in all_lines:
        if other['name'] == conn['name']:
            continue
        if conn['geometry'].intersects(other['geometry']):
            intersection = conn['geometry'].intersection(other['geometry'])
            if not intersection.is_empty:
                if intersection.geom_type == 'Point':
                    pts = [(intersection.x, intersection.y)]
                elif intersection.geom_type == 'MultiPoint':
                    pts = [(p.x, p.y) for p in intersection.geoms]
                else:
                    pts = [('complex', 'complex')]
                for x, y in pts:
                    junctions.append((other['system'], other['name'], x, y))
        elif conn['geometry'].distance(other['geometry']) < 0.002:
            d = conn['geometry'].distance(other['geometry'])
            junctions.append((other['system'], other['name'], f'NEAR {d*111:.0f}m', ''))
    
    if junctions:
        for sys_name, line_name, x, y in junctions:
            print(f"    → [{sys_name:>7s}] {line_name:<45s} at ({x}, {y})")
    else:
        print(f"    → NO JUNCTIONS")

# ============================================================
# 3. TRACE: Metro Imaichi (I) → connectors → Fukukyu → Fukushima Airport
# ============================================================
print("\n\n=== TRACING: METRO IMAICHI (I) → FUKUSHIMA AIRPORT ===\n")

# Find all lines that the Imaichi Line (I) intersects with
imaichi_line = None
for l in all_lines:
    if l['system'] == 'Metro' and l['name'] == 'Imaichi Line':
        imaichi_line = l
        break
    if l['system'] == 'Metro' and 'imaichi' in l['name'].lower():
        imaichi_line = l
        break

if imaichi_line:
    print(f"  Metro Imaichi Line found: {imaichi_line['name']}")
    print(f"  Lines that Imaichi intersects/connects:")
    for other in all_lines:
        if other['name'] == imaichi_line['name']:
            continue
        if imaichi_line['geometry'].intersects(other['geometry']):
            intersection = imaichi_line['geometry'].intersection(other['geometry'])
            if not intersection.is_empty:
                print(f"    → [{other['system']:>7s}] {other['name']}")
        elif imaichi_line['geometry'].distance(other['geometry']) < 0.002:
            d = imaichi_line['geometry'].distance(other['geometry'])
            print(f"    → [{other['system']:>7s}] {other['name']} (NEAR {d*111:.0f}m)")
else:
    print("  Metro Imaichi Line NOT FOUND")
    # List all Metro lines to find it
    for l in all_lines:
        if l['system'] == 'Metro':
            print(f"    Metro line: {l['name']}")

# ============================================================
# 4. TRACE: Toukai Main Line → connectors
# ============================================================
print("\n=== TRACING: TOUKAI MAIN LINE CONNECTIONS ===\n")

toukai = None
for l in all_lines:
    if 'toukai' in l['name'].lower() and 'main' in l['name'].lower():
        toukai = l
        break

if toukai:
    print(f"  {toukai['name']} [{toukai['system']}]")
    for other in all_lines:
        if other['name'] == toukai['name']:
            continue
        if toukai['geometry'].intersects(other['geometry']):
            intersection = toukai['geometry'].intersection(other['geometry'])
            if not intersection.is_empty:
                print(f"    → [{other['system']:>7s}] {other['name']}")
        elif toukai['geometry'].distance(other['geometry']) < 0.002:
            d = toukai['geometry'].distance(other['geometry'])
            print(f"    → [{other['system']:>7s}] {other['name']} (NEAR {d*111:.0f}m)")

# ============================================================
# 5. TRACE: Fukukyu Fukushima Line → connectors
# ============================================================
print("\n=== TRACING: FUKUKYU FUKUSHIMA LINE CONNECTIONS ===\n")

fukukyu = None
for l in all_lines:
    if 'fukukyu' in l['name'].lower() and 'fukushima' in l['name'].lower():
        fukukyu = l
        break

if fukukyu:
    print(f"  {fukukyu['name']} [{fukukyu['system']}]")
    for other in all_lines:
        if other['name'] == fukukyu['name']:
            continue
        if fukukyu['geometry'].intersects(other['geometry']):
            intersection = fukukyu['geometry'].intersection(other['geometry'])
            if not intersection.is_empty:
                print(f"    → [{other['system']:>7s}] {other['name']}")
        elif fukukyu['geometry'].distance(other['geometry']) < 0.002:
            d = fukukyu['geometry'].distance(other['geometry'])
            print(f"    → [{other['system']:>7s}] {other['name']} (NEAR {d*111:.0f}m)")

# ============================================================
# 6. FULL PATH: Imaichi → Toukai-Imaichi Link → Toukai → Toukai-Fukukyu Link → Fukukyu → Fukushima Airport
# ============================================================
print("\n=== FULL PATH ANALYSIS ===\n")

# Check each link in the chain
chain = [
    ('Metro Imaichi Line', 'Toukai-Imaichi Rail Link'),
    ('Toukai-Imaichi Rail Link', 'Toukai Main Line'),
    ('Toukai Main Line', 'Toukai-Fukukyu Connecting Link'),
    ('Toukai-Fukukyu Connecting Link', 'Fukukyu Fukushima Line'),
    ('Fukukyu Fukushima Line', 'Fukuden Fukushima Airport Line'),
    ('Fukuden Fukushima Airport Line', 'OR Fukushima Airport Line'),
]

for line_a_name, line_b_name in chain:
    la = next((l for l in all_lines if l['name'].lower() == line_a_name.lower()), None)
    lb = next((l for l in all_lines if l['name'].lower() == line_b_name.lower()), None)
    
    if not la:
        print(f"  {line_a_name} → {line_b_name}: {line_a_name} NOT FOUND")
        # Try partial match
        for l in all_lines:
            if line_a_name.lower().split()[0] in l['name'].lower():
                print(f"    Possible: {l['name']} [{l['system']}]")
        continue
    if not lb:
        print(f"  {line_a_name} → {line_b_name}: {line_b_name} NOT FOUND")
        for l in all_lines:
            if line_b_name.lower().split()[0] in l['name'].lower():
                print(f"    Possible: {l['name']} [{l['system']}]")
        continue
    
    if la['geometry'].intersects(lb['geometry']):
        print(f"  {line_a_name} → {line_b_name}: CONNECTED (intersection)")
    elif la['geometry'].distance(lb['geometry']) < 0.002:
        d = la['geometry'].distance(lb['geometry'])
        print(f"  {line_a_name} → {line_b_name}: NEAR ({d*111:.0f}m)")
    else:
        d = la['geometry'].distance(lb['geometry'])
        print(f"  {line_a_name} → {line_b_name}: NOT CONNECTED ({d*111:.0f}m apart)")

# ============================================================
# 7. ALSO CHECK: Imaichi → Toukai-Imaichi Rail Link specifically
# ============================================================
print("\n=== DETAILED: TOUKAI-IMAICHI RAIL LINK ===\n")

imaichi_link = next((l for l in all_lines if 'imaichi' in l['name'].lower() and ('link' in l['name'].lower() or 'rail' in l['name'].lower())), None)
if imaichi_link:
    print(f"  Found: {imaichi_link['name']} [{imaichi_link['system']}]")
    print(f"  Connects to:")
    for other in all_lines:
        if other['name'] == imaichi_link['name']:
            continue
        if imaichi_link['geometry'].intersects(other['geometry']):
            intersection = imaichi_link['geometry'].intersection(other['geometry'])
            if not intersection.is_empty:
                print(f"    → [{other['system']:>7s}] {other['name']}")
        elif imaichi_link['geometry'].distance(other['geometry']) < 0.002:
            d = imaichi_link['geometry'].distance(other['geometry'])
            print(f"    → [{other['system']:>7s}] {other['name']} (NEAR {d*111:.0f}m)")
else:
    print("  Toukai-Imaichi Rail Link NOT FOUND")
    print("  Lines with 'imaichi' in name:")
    for l in all_lines:
        if 'imaichi' in l['name'].lower():
            print(f"    {l['name']} [{l['system']}]")
    print("  Lines with 'link' in name:")
    for l in all_lines:
        if 'link' in l['name'].lower():
            print(f"    {l['name']} [{l['system']}]")

# ============================================================
# 8. TOUKAI-FUKUKYU CONNECTING LINK
# ============================================================
print("\n=== DETAILED: TOUKAI-FUKUKYU CONNECTING LINK ===\n")

fukukyu_link = next((l for l in all_lines if 'fukukyu' in l['name'].lower() and ('link' in l['name'].lower() or 'connect' in l['name'].lower())), None)
if fukukyu_link:
    print(f"  Found: {fukukyu_link['name']} [{fukukyu_link['system']}]")
    print(f"  Connects to:")
    for other in all_lines:
        if other['name'] == fukukyu_link['name']:
            continue
        if fukukyu_link['geometry'].intersects(other['geometry']):
            intersection = fukukyu_link['geometry'].intersection(other['geometry'])
            if not intersection.is_empty:
                print(f"    → [{other['system']:>7s}] {other['name']}")
        elif fukukyu_link['geometry'].distance(other['geometry']) < 0.002:
            d = fukukyu_link['geometry'].distance(other['geometry'])
            print(f"    → [{other['system']:>7s}] {other['name']} (NEAR {d*111:.0f}m)")
else:
    print("  Toukai-Fukukyu Connecting Link NOT FOUND")
    print("  Lines with 'fukukyu' in name:")
    for l in all_lines:
        if 'fukukyu' in l['name'].lower():
            print(f"    {l['name']} [{l['system']}]")
