import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
lines = gpd.read_file(path)

print("=== LINE COLUMNS ===")
print(lines.columns.tolist())
print()

print("=== LINE DATA ===")
for _, row in lines.iterrows():
    lc = str(row.get('letter code', '')).strip()
    print(f"  {lc}: {dict((k, str(v)[:50]) for k, v in row.items() if k != 'geometry')}")
