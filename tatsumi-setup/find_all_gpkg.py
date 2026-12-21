import os, sys
sys.stdout.reconfigure(encoding='utf-8')
# Search ALL gpkg files on B: drive
for root, dirs, files in os.walk(r'B:\02_GIT CONNECTED'):
    for f in files:
        if f.endswith('.gpkg'):
            path = os.path.join(root, f)
            size = os.path.getsize(path)
            if size > 10000:  # Skip tiny files
                print(f'{size/1024:.0f} KB — {path}')
