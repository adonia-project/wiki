import os, sys
sys.stdout.reconfigure(encoding='utf-8')
# Search for gpkg files that might have transit line data
for root, dirs, files in os.walk(r'B:\02_GIT CONNECTED'):
    for f in files:
        if f.endswith('.gpkg') and ('metro' in f.lower() or 'transit' in f.lower() or 'rail' in f.lower() or 'line' in f.lower() or 'or_' in f.lower() or 'okami' in f.lower()):
            path = os.path.join(root, f)
            size = os.path.getsize(path)
            if size > 1000:  # Skip tiny files
                print(f'{path} ({size/1024:.0f} KB)')
