import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
gpkg = r'B:\02_GIT CONNECTED\wiki\okaiken.gpkg'
conn = sqlite3.connect(gpkg)
cur = conn.cursor()
cur.execute("SELECT table_name FROM gpkg_contents WHERE data_type='features'")
layers = [r[0] for r in cur.fetchall()]
print(f'Layers: {layers}')
for layer in layers:
    cur.execute(f'SELECT COUNT(*) FROM "{layer}"')
    count = cur.fetchone()[0]
    cur.execute(f'PRAGMA table_info("{layer}")')
    cols = [r[1] for r in cur.fetchall()]
    print(f'  {layer}: {count} rows, cols: {cols}')
conn.close()
