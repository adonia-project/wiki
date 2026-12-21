import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

r = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg')

# Filter to Okami Metropolis only
okami = r[r['prefecture'] == 'Okami Metropolis'].copy()
okami.sort_values('daily_ridership', ascending=False, inplace=True)

print(f"BUSIEST STATIONS IN OKAMI METROPOLIS ({len(okami)} stations)")
print(f"{'#':>3s} {'STATION':<35s} {'SYS':>7s} {'LINES':>5s} {'DAILY':>9s}  {'LOCAL':>7s} {'HUB':>7s}  {'AREA':<15s} {'DIST':>5s}")
print("-" * 110)

for rank, (_, s) in enumerate(okami.head(50).iterrows(), 1):
    print(f"{rank:>3d} {s['name']:<35s} {s['system']:>7s} {s['n_lines']:>5d} {s['daily_ridership']:>9,}  {s['local_ridership']:>7,} {s['hub_bonus']:>7,}  {s['area_name']:<15s} {s['d_center_km']:>5.1f}km")

print(f"\n  ...showing top 50 of {len(okami)} stations in Okami Metropolis")
print(f"  Total Okami daily ridership: {okami['daily_ridership'].sum():,}")
