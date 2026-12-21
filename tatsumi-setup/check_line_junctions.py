import geopandas as gpd
import sys, math
from shapely.geometry import Point, LineString
from shapely.ops import nearest_points
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Load all line geometries
print("Loading line geometries...")

# OR lines
or_lines = gpd.read_file(base + r'\OR Railways\Okami City Netwrok.gpkg')
print(f"  OR lines: {len(or_lines)} features")
print(f"  OR columns: {list(or_lines.columns)}")
for _, row in or_lines.iterrows():
    print(f"    {row.get('Line Name', '?')}")

# Metro lines
metro_lines = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg', layer='00_OKAMI METRO')
print(f"\n  Metro lines: {len(metro_lines)} features")

# Private lines (use original, not smoothed)
priv_lines = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS.gpkg', layer='01_OKAMI PRIVATE RAILWAYS')
print(f"  Private lines: {len(priv_lines)} features")

# Build a list of all lines with their system and name
all_lines = []
for _, row in or_lines.iterrows():
    name = str(row.get('Line Name', '')).strip()
    all_lines.append({'name': name, 'system': 'OR', 'geometry': row.geometry})
for _, row in metro_lines.iterrows():
    name = str(row.get('Name', '')).strip()
    all_lines.append({'name': name, 'system': 'Metro', 'geometry': row.geometry})
for _, row in priv_lines.iterrows():
    name = str(row.get('line_name', '')).strip()
    all_lines.append({'name': name, 'system': 'Private', 'geometry': row.geometry})

print(f"\n  Total lines: {len(all_lines)}")

# ============================================================
# CHECK JUNCTIONS BETWEEN AIRPORT LINES AND ALL OTHER LINES
# ============================================================
# A junction = lines intersect or come within 200m of each other

airport_line_names = [
    'Tokuden Airport Express Line',
    'Fukuden Fukushima Airport Line',
    'OR Fukushima Airport Line',
    'OR Tokuyama Hirao Airport Line',
    'OR Okami-Tobu Line',
]

print("\n=== LINE JUNCTION CHECK ===\n")

for airport_line_name in airport_line_names:
    # Find the airport line
    airport_line = None
    for l in all_lines:
        if l['name'] == airport_line_name:
            airport_line = l
            break
    
    if not airport_line:
        print(f"  {airport_line_name}: NOT FOUND IN LINE GEOMETRIES")
        # Check partial match
        for l in all_lines:
            if airport_line_name.lower() in l['name'].lower() or l['name'].lower() in airport_line_name.lower():
                print(f"    Possible match: {l['name']} ({l['system']})")
        continue
    
    print(f"  {airport_line_name} [{airport_line['system']}]")
    print(f"    Length: {airport_line['geometry'].length:.4f} degrees")
    
    found_junctions = []
    for other_line in all_lines:
        if other_line['name'] == airport_line_name:
            continue
        
        # Check if lines intersect
        if airport_line['geometry'].intersects(other_line['geometry']):
            # Find intersection points
            intersection = airport_line['geometry'].intersection(other_line['geometry'])
            if intersection.is_empty:
                continue
            
            if intersection.geom_type == 'Point':
                pts = [intersection]
            elif intersection.geom_type == 'MultiPoint':
                pts = list(intersection.geoms)
            elif intersection.geom_type == 'GeometryCollection':
                pts = [g for g in intersection.geoms if g.geom_type == 'Point']
            else:
                pts = [Point(intersection.coords[0])] if hasattr(intersection, 'coords') else []
            
            for pt in pts:
                found_junctions.append({
                    'other_line': other_line['name'],
                    'other_system': other_line['system'],
                    'point': pt,
                    'type': 'INTERSECT'
                })
        
        # Also check if lines come within 200m (0.002 degrees)
        elif airport_line['geometry'].distance(other_line['geometry']) < 0.002:
            # Find nearest points
            near_pts = nearest_points(airport_line['geometry'], other_line['geometry'])
            d = airport_line['geometry'].distance(other_line['geometry'])
            found_junctions.append({
                'other_line': other_line['name'],
                'other_system': other_line['system'],
                'point': near_pts[0],
                'type': f'NEAR ({d*111:.0f}m)'
            })
    
    if found_junctions:
        print(f"    JUNCTIONS FOUND ({len(found_junctions)}):")
        for j in found_junctions:
            print(f"      [{j['other_system']:>7s}] {j['other_line']:<40s} {j['type']}  at ({j['point'].x:.4f}, {j['point'].y:.4f})")
    else:
        print(f"    NO JUNCTIONS FOUND")
    print()

# ============================================================
# ALSO: Check all Private line junctions to see the full network
# ============================================================
print("\n=== ALL PRIVATE LINE JUNCTIONS WITH OR ===\n")
for pl in all_lines:
    if pl['system'] != 'Private':
        continue
    junctions = []
    for ol in all_lines:
        if ol['system'] != 'OR':
            continue
        if pl['geometry'].intersects(ol['geometry']):
            intersection = pl['geometry'].intersection(ol['geometry'])
            if not intersection.is_empty:
                junctions.append(ol['name'])
        elif pl['geometry'].distance(ol['geometry']) < 0.002:
            junctions.append(f"{ol['name']} (near)")
    
    if junctions:
        print(f"  {pl['name']:<40s} → {', '.join(junctions)}")
    else:
        print(f"  {pl['name']:<40s} → NO OR JUNCTION")
