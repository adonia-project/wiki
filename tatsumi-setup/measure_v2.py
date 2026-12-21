import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

def line_length_km(geom):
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

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# OR lines
or_lines = gpd.read_file(f'{base}\\OR Railways\\Okami City Netwrok.gpkg')
print(f"OR lines layers: {or_lines.columns.tolist()}")
print(f"  Features: {len(or_lines)}")
or_length = sum(line_length_km(row.geometry) for _, row in or_lines.iterrows())
print(f"  Total OR route length: {or_length:.1f} km")

# Metro lines
metro_lines = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO.gpkg')
metro_lines2 = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\Metro Lines.gpkg')
print(f"\nMetro lines (00_OKAMI METRO): {len(metro_lines)} features, columns: {list(metro_lines.columns)}")
m1 = sum(line_length_km(row.geometry) for _, row in metro_lines.iterrows())
print(f"  Length: {m1:.1f} km")
print(f"Metro lines (Metro Lines.gpkg): {len(metro_lines2)} features, columns: {list(metro_lines2.columns)}")
m2 = sum(line_length_km(row.geometry) for _, row in metro_lines2.iterrows())
print(f"  Length: {m2:.1f} km")

# Private lines
private_lines = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS.gpkg')
print(f"\nPrivate lines: {len(private_lines)} features, columns: {list(private_lines.columns)}")
p_length = sum(line_length_km(row.geometry) for _, row in private_lines.iterrows())
print(f"  Total Private route length: {p_length:.1f} km")

# Also the smoothed version
private_smoothed = gpd.read_file(f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS SMOOTHED.gpkg')
print(f"Private smoothed: {len(private_smoothed)} features")
ps_length = sum(line_length_km(row.geometry) for _, row in private_smoothed.iterrows())
print(f"  Length: {ps_length:.1f} km")

print(f"\n=== TOTALS ===")
print(f"  OR: {or_length:.1f} km")
print(f"  Metro: {m1:.1f} km (or {m2:.1f} km from Metro Lines.gpkg)")
print(f"  Private: {p_length:.1f} km")
total = or_length + m1 + p_length
print(f"  TOTAL: {total:.1f} km")
