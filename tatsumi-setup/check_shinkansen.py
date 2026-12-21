import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

or_s = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')

print('shinkansen_interchange values:', or_s['shinkansen_interchange'].value_counts().to_dict())
print()

shink = or_s[or_s['shinkansen_interchange'].notna() & (or_s['shinkansen_interchange'] != '')]
print(f'Stations with shinkansen ({len(shink)}):')
for _, row in shink.iterrows():
    print(f"  {row['name_en']:<30s} shinkansen={row['shinkansen_interchange']}  line={row['line_name']}")
