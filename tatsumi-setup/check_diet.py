import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

r = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg')

# National Diet stations
nd = r[r['name'].str.contains('National Diet', case=False, na=False)]
print("NATIONAL DIET STATIONS:")
for _, s in nd.iterrows():
    print(f"  {s['name']:<35s} {s['system']:>7s} lines={s['n_lines']} daily={s['daily_ridership']:>6,} local={s['local_ridership']:>6,} hub={s['hub_bonus']:>6,}")

# Okami Chuo stations
print("\nOKAMI CHUO STATIONS:")
oc = r[r['name'].str.contains('Okami Chuo', case=False, na=False)]
for _, s in oc.iterrows():
    print(f"  {s['name']:<35s} {s['system']:>7s} lines={s['n_lines']} daily={s['daily_ridership']:>6,} local={s['local_ridership']:>6,} hub={s['hub_bonus']:>6,}")

# Otemachi stations
print("\nOTEMACHI STATIONS:")
ot = r[r['name'].str.contains('Otemachi', case=False, na=False)]
for _, s in ot.iterrows():
    print(f"  {s['name']:<35s} {s['system']:>7s} lines={s['n_lines']} daily={s['daily_ridership']:>6,} local={s['local_ridership']:>6,} hub={s['hub_bonus']:>6,}")
