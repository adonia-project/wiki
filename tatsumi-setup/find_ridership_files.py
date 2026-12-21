import os, sys
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS'

# Find ridership and shinkansen files
for root, dirs, files in os.walk(base):
    for f in files:
        if 'ridership' in f.lower() or 'rider' in f.lower():
            print(os.path.join(root, f))
        if 'shinkansen' in f.lower():
            print(os.path.join(root, f))
