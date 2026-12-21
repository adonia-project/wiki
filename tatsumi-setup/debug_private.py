import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
wiki_base = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\map_data'

priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

print('First 5 Private stations:')
for _, row in priv.head(5).iterrows():
    print(f"  {row['name_en']:<30s} ward={row.get('ward','')}  geom=({row.geometry.x:.4f}, {row.geometry.y:.4f})")

print()
pref = gpd.read_file(wiki_base + r'\prefecture_borders\Okaiken_Prefectures_Table_ISO_OK-01.gpkg')
print(f'OK-01 bounds: {pref.total_bounds}')
print(f'OK-01 name: {pref["Prefecture_Name"].iloc[0]}')

# Check first few Private stations
for i, (_, row) in enumerate(priv.head(5).iterrows()):
    pt = row.geometry
    inside = pref.geometry.iloc[0].contains(pt)
    dist = pref.geometry.iloc[0].distance(pt)
    print(f"  {row['name_en']}: inside OK-01={inside}, distance={dist:.4f}")

# Check how many Private stations have ward data
ward_count = priv['ward'].notna().sum()
print(f"\nPrivate stations with ward: {ward_count} / {len(priv)}")
print(f"Unique wards: {priv['ward'].dropna().unique()[:10]}")
