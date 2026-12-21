import os, sys
sys.stdout.reconfigure(encoding='utf-8')
base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS'
count = 0
for f in os.listdir(base):
    if f.startswith('OKMUN_') and f.endswith('.gpkg'):
        count += 1
        if count <= 3:
            print(f)
print(f"\nTotal OKMUN files: {count}")
