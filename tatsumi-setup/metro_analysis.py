import geopandas as gpd
import sys
import math
import json

sys.stdout.reconfigure(encoding='utf-8')

# Load data
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(stations_path)
lines = gpd.read_file(lines_path)

# Haversine distance
def haversine(lon1, lat1, lon2, lat2):
    R = 6371.0
    lon1, lat1, lon2, lat2 = map(math.radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    return R * c

# Print lines summary
print("LINES SUMMARY")
print("=" * 80)
for i, row in lines.iterrows():
    name = row['Name']
    code = row['letter code']
    color = row['line_color']
    length = row['length_km']
    print(f"  Line {i+1}: {name} (code={code}, color={color}, length={length:.2f}km)")

print()

# Print stations by line
line_codes_in_stations = sorted(stations['line_code'].dropna().unique())
print(f"Line codes found in station data: {line_codes_in_stations}")
print()

# For each line, calculate distances
for line_code in line_codes_in_stations:
    line_stations = stations[stations['line_code'] == line_code].copy()
    # Sort by sequence (handle NaN)
    if line_stations['sequence'].isna().all():
        # No sequence data - just output as-is
        print(f"\n{'='*80}")
        print(f"LINE {line_code} - {len(line_stations)} stations (no sequence data)")
        print(f"{'='*80}")
        for idx, row in line_stations.iterrows():
            lon, lat = row.geometry.x, row.geometry.y
            print(f"  {row['station_id']}\t{row['name_en']}\t{row['name_jp']}\tlat={lat:.5f}\tlon={lon:.5f}")
    else:
        line_stations = line_stations.sort_values('sequence')
        print(f"\n{'='*80}")
        print(f"LINE {line_code} - {len(line_stations)} stations")
        print(f"{'='*80}")
        prev_lon = prev_lat = None
        total = 0
        for idx, row in line_stations.iterrows():
            lon, lat = row.geometry.x, row.geometry.y
            if prev_lon is not None:
                dist = haversine(prev_lon, prev_lat, lon, lat)
                total += dist
                print(f"  {row['station_id']}\t{row['name_en']}\t{row['name_jp']}\t{dist:.3f}\t{total:.3f}\tlat={lat:.5f}\tlon={lon:.5f}")
            else:
                print(f"  {row['station_id']}\t{row['name_en']}\t{row['name_jp']}\t-\t0.000\tlat={lat:.5f}\tlon={lon:.5f}")
            prev_lon, prev_lat = lon, lat
        print(f"  TOTAL (Haversine): {total:.3f} km")

# Also output coordinate bounds for ward allocation
print(f"\n{'='*80}")
print("COORDINATE BOUNDS FOR ALL STATIONS")
print(f"{'='*80}")
all_lons = [row.geometry.x for _, row in stations.iterrows()]
all_lats = [row.geometry.y for _, row in stations.iterrows()]
print(f"  Lon range: {min(all_lons):.5f} to {max(all_lons):.5f}")
print(f"  Lat range: {min(all_lats):.5f} to {max(all_lats):.5f}")
print(f"  Center: lon={sum(all_lons)/len(all_lons):.5f}, lat={sum(all_lats)/len(all_lats):.5f}")

# Miyoshi Line detailed analysis for ward allocation
print(f"\n{'='*80}")
print("MIYOSHI LINE - COORDINATE ANALYSIS FOR WARD ALLOCATION")
print(f"{'='*80}")
m_stations = stations[stations['line_code'] == 'M'].sort_values('sequence')
for idx, row in m_stations.iterrows():
    lon, lat = row.geometry.x, row.geometry.y
    print(f"  M{int(row['sequence']):02d}\t{row['name_en']}\t{row['name_jp']}\t{lat:.5f}\t{lon:.5f}")
