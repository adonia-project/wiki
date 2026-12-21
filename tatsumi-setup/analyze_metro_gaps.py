import geopandas as gpd
import json, sys
from shapely.geometry import Point, LineString
from shapely.ops import nearest_points
import math
sys.stdout.reconfigure(encoding='utf-8')

lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
wards_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg'

lines = gpd.read_file(lines_path)
stations = gpd.read_file(stations_path)
wards = gpd.read_file(wards_path)

print(f"Lines: {len(lines)}")
print(f"Line columns: {list(lines.columns)}")
print(f"Stations: {len(stations)}")
print(f"Station columns: {list(stations.columns)}")
print()

# Print line info
print("=== LINES ===")
for _, row in lines.iterrows():
    print(f"  {row.to_dict()}")

print("\n=== STATION COUNT PER LINE ===")
for line_code in sorted(stations['line_code'].astype(str).str.strip().unique()):
    count = len(stations[stations['line_code'].astype(str).str.strip() == line_code])
    print(f"  {line_code}: {count} stations")
