import os, sys
sys.stdout.reconfigure(encoding='utf-8')
base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS'
for root, dirs, files in os.walk(base):
    for f in files:
        if ('RIVER' in f.upper() or 'PEAK' in f.upper() or 'LAKE' in f.upper()) and f.endswith('.gpkg') and 'OKMUN' not in f:
            print(os.path.join(root, f))
