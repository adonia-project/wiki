import os, sys
sys.stdout.reconfigure(encoding='utf-8')
base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS'
# Search recursively for OKMUN files
for root, dirs, files in os.walk(base):
    for f in files:
        if f.startswith('OKMUN_') and f.endswith('.gpkg'):
            print(os.path.join(root, f))
            break  # just show first one per directory
