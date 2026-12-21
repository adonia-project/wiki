import geopandas as gpd
import os, sys
sys.stdout.reconfigure(encoding='utf-8')

# Find the wards file
base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS'
for root, dirs, files in os.walk(base):
    for f in files:
        if 'WARD' in f.upper() and f.endswith('.gpkg'):
            print(os.path.join(root, f))
