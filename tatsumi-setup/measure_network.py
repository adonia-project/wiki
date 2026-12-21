import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

def line_length_km(geom):
    """Approximate length of a LineString/MultiLineString in km."""
    if geom.geom_type == 'LineString':
        length = 0
        coords = list(geom.coords)
        for i in range(len(coords) - 1):
            dx = (coords[i+1][0] - coords[i][0]) * 106.5
            dy = (coords[i+1][1] - coords[i][1]) * 111.0
            length += math.sqrt(dx**2 + dy**2)
        return length
    elif geom.geom_type == 'MultiLineString':
        return sum(line_length_km(line) for line in geom.geoms)
    return 0

# Load line geometries
# OR lines
or_lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Lines v5b.gpkg'
try:
    or_lines = gpd.read_file(or_lines_path)
    print(f"OR lines: {len(or_lines)} features, columns: {list(or_lines.columns)}")
    or_length = sum(line_length_km(row.geometry) for _, row in or_lines.iterrows())
    print(f"  Total OR route length: {or_length:.1f} km")
except Exception as e:
    print(f"  OR lines error: {e}")
    or_length = 0

# Metro lines
metro_lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO LINES.gpkg'
try:
    metro_lines = gpd.read_file(metro_lines_path)
    print(f"\nMetro lines: {len(metro_lines)} features, columns: {list(metro_lines.columns)}")
    metro_length = sum(line_length_km(row.geometry) for _, row in metro_lines.iterrows())
    print(f"  Total Metro route length: {metro_length:.1f} km")
except Exception as e:
    print(f"  Metro lines error: {e}")
    metro_length = 0

# Private lines
private_lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS LINES.gpkg'
try:
    private_lines = gpd.read_file(private_lines_path)
    print(f"\nPrivate lines: {len(private_lines)} features, columns: {list(private_lines.columns)}")
    private_length = sum(line_length_km(row.geometry) for _, row in private_lines.iterrows())
    print(f"  Total Private route length: {private_length:.1f} km")
except Exception as e:
    print(f"  Private lines error: {e}")
    private_length = 0

# Station counts
or_stations = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')
metro_stations = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
private_stations = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

or_lines_count = or_stations['line_name'].nunique()
metro_lines_count = metro_stations['line_id'].nunique() if 'line_id' in metro_stations.columns else 0
private_lines_count = private_stations['line_name'].nunique()

print(f"\n=== OKAMI METROPOLITAN RAILWAY SUMMARY ===\n")
print(f"  OR (Public Railways):")
print(f"    Lines: {or_lines_count}")
print(f"    Stations: {len(or_stations)}")
print(f"    Route length: {or_length:.1f} km")
print(f"  Metro (Subway):")
print(f"    Lines: {metro_lines_count}")
print(f"    Stations: {len(metro_stations)}")
print(f"    Route length: {metro_length:.1f} km")
print(f"  Private Railways:")
print(f"    Lines: {private_lines_count}")
print(f"    Stations: {len(private_stations)}")
print(f"    Route length: {private_length:.1f} km")
print(f"\n  TOTAL:")
print(f"    Lines: {or_lines_count + metro_lines_count + private_lines_count}")
print(f"    Stations: {len(or_stations) + len(metro_stations) + len(private_stations)}")
print(f"    Route length: {or_length + metro_length + private_length:.1f} km")
print(f"    Operators: 1 (OR) + 1 (Metro) + 8 (Private) = ~10")

# Count unique private companies
companies = set()
for _, row in private_stations.iterrows():
    line = str(row.get('line_name', '')).strip()
    # Company is usually the first word(s) before the line name
    parts = line.split()
    if parts:
        companies.add(parts[0])
print(f"    Private companies: {sorted(companies)}")
