import os, sys
sys.stdout.reconfigure(encoding='utf-8')
base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS'
for f in os.listdir(base):
    if 'RIVER' in f.upper() and f.endswith('.gpkg'):
        print(f)
print()
for f in os.listdir(base):
    if 'PEAK' in f.upper() and f.endswith('.gpkg'):
        print(f)
print()
for f in os.listdir(base):
    if 'LAKE' in f.upper() and f.endswith('.gpkg'):
        print(f)
