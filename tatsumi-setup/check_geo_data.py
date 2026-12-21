import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

# Load everything
stations_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg'
stations = gpd.read_file(stations_path, layer='Private Railways Stations')

or_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
or_stations = gpd.read_file(or_path, layer='OR Stations')

peaks_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\PEAKS NOT STALE.gpkg'
peaks = gpd.read_file(peaks_path)

lakes_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\LAKES NOT STALE.gpkg'
lakes = gpd.read_file(lakes_path)

rivers_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\RIVERS NOT STALE.gpkg'
rivers = gpd.read_file(rivers_path)

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# Check what data we have
print("=== GEOGRAPHIC DATA ===")
print(f"  Peaks: {len(peaks)}  columns: {list(peaks.columns)}")
print(f"  Lakes: {len(lakes)}  columns: {list(lakes.columns)}")
print(f"  Rivers: {len(rivers)}  columns: {list(rivers.columns)}")

# Show sample of each
print("\n  Sample peaks:")
for _, row in peaks.head(3).iterrows():
    name = str(row.get('name', '')).strip()
    kanji = str(row.get('kanji', '')).strip()
    elev = row.get('elevation', 0)
    pt = row.geometry
    print(f"    {name:20s}  {kanji:10s}  {elev:.0f}m  ({pt.x:.4f}, {pt.y:.4f})")

print("\n  Sample lakes:")
for _, row in lakes.head(3).iterrows():
    cols = {c: str(row[c]).strip() for c in lakes.columns if c != 'geometry'}
    pt = row.geometry
    print(f"    {cols}  ({pt.x:.4f}, {pt.y:.4f})")

print("\n  Sample rivers:")
for _, row in rivers.head(3).iterrows():
    cols = {c: str(row[c]).strip() for c in rivers.columns if c != 'geometry'}
    pt = row.geometry
    print(f"    {cols}  type={pt.geom_type}")

# Also check OR station municipality/prefecture data for nearby town names
print("\n  OR station municipalities (for town name reference):")
from collections import defaultdict
mun_stations = defaultdict(list)
for _, row in or_stations.iterrows():
    mun = str(row.get('municipality', '')).strip()
    pref = str(row.get('prefecture', '')).strip()
    name = str(row.get('name_en', '')).strip()
    pt = row.geometry
    mun_stations[mun].append((name, pref, pt))

for mun in sorted(mun_stations.keys())[:20]:
    entries = mun_stations[mun]
    print(f"    {mun:20s}  ({len(entries)} stations)  pref={entries[0][1]}")
