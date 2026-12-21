import geopandas as gpd, sys, math
from shapely.geometry import Point, LineString
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\Okami City Netwrok.gpkg'
gdf = gpd.read_file(path, layer='Okami City Netwrok')

print("=== ALL LINE GEOMETRIES ===")
for _, r in gdf.iterrows():
    ln = r['Line Name']
    geom = r.geometry
    length_km = geom.length * 111 * 106.5 / (111 * 106.5)  # rough
    # Better: use coordinate differences
    coords = list(geom.coords)
    total = 0
    for i in range(1, len(coords)):
        dx = (coords[i][0] - coords[i-1][0]) * 106.5
        dy = (coords[i][1] - coords[i-1][1]) * 111.0
        total += math.sqrt(dx*dx + dy*dy)
    start = coords[0]
    end = coords[-1]
    print(f"\n  {ln}  ({len(coords)} points, ~{total:.1f}km)")
    print(f"    Start: ({start[1]:.4f}, {start[0]:.4f})")
    print(f"    End:   ({end[1]:.4f}, {end[0]:.4f})")

# Now check specifically for lines that might be the new Shinagawa-Hirogawa line
print("\n\n=== LINES NOT IN OR STATIONS GeoPackage ===")
# Load OR stations to compare line names
base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')
or_lines = set(or_s['line_name'].unique())

for _, r in gdf.iterrows():
    ln = r['Line Name'].strip()
    if ln not in or_lines:
        geom = r.geometry
        coords = list(geom.coords)
        total = 0
        for i in range(1, len(coords)):
            dx = (coords[i][0] - coords[i-1][0]) * 106.5
            dy = (coords[i][1] - coords[i-1][1]) * 111.0
            total += math.sqrt(dx*dx + dy*dy)
        start = coords[0]
        end = coords[-1]
        print(f"\n  {ln}  ({len(coords)} points, ~{total:.1f}km)")
        print(f"    Start: ({start[1]:.4f}, {start[0]:.4f})")
        print(f"    End:   ({end[1]:.4f}, {end[0]:.4f})")
        # Show all coords
        for i, c in enumerate(coords):
            print(f"    pt{i}: ({c[1]:.4f}, {c[0]:.4f})")

# Also check the Fukushima Line geometry
print("\n\n=== FUKUSHIMA LINE GEOMETRY ===")
for _, r in gdf.iterrows():
    if 'fukushima' in r['Line Name'].lower():
        geom = r.geometry
        coords = list(geom.coords)
        total = 0
        for i in range(1, len(coords)):
            dx = (coords[i][0] - coords[i-1][0]) * 106.5
            dy = (coords[i][1] - coords[i-1][1]) * 111.0
            total += math.sqrt(dx*dx + dy*dy)
        print(f"  {r['Line Name']}  ({len(coords)} points, ~{total:.1f}km)")
        print(f"    Start: ({coords[0][1]:.4f}, {coords[0][0]:.4f})")
        print(f"    End:   ({coords[-1][1]:.4f}, {coords[-1][0]:.4f})")
