import sqlite3, sys, os
sys.stdout.reconfigure(encoding='utf-8')
base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS'
for root, dirs, files in os.walk(base):
    for f in files:
        if f.endswith('.gpkg') and ('ward' in f.lower() or 'muni' in f.lower() or 'city' in f.lower() or 'border' in f.lower() or 'pref' in f.lower() or 'OKAIKEN' in f.upper()):
            path = os.path.join(root, f)
            try:
                conn = sqlite3.connect(path)
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                tables = [r[0] for r in cursor.fetchall()]
                for t in tables:
                    if 'gpkg_' in t or 'rtree' in t or 'sqlite' in t:
                        continue
                    cursor.execute(f'PRAGMA table_info("{t}")')
                    cols = [r[1] for r in cursor.fetchall()]
                    cursor.execute(f'SELECT COUNT(*) FROM "{t}"')
                    count = cursor.fetchone()[0]
                    print(f'{f} -> {t}: {count} rows, cols: {cols}')
                conn.close()
            except Exception as e:
                print(f'{f}: ERROR {e}')
