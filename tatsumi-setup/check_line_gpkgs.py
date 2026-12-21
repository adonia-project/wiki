import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

files = [
    f'{base}\\Non OR Railways of Okaiken\\00_OKAMI METRO.gpkg',
    f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS.gpkg',
    f'{base}\\Non OR Railways of Okaiken\\01_OKAMI PRIVATE RAILWAYS SMOOTHED.gpkg',
    f'{base}\\Non OR Railways of Okaiken\\Metro Lines.gpkg',
    f'{base}\\Train Lines.gpkg',
    f'{base}\\OR Railways\\Okami City Netwrok.gpkg',
]

for f in files:
    print(f'\n=== {f.split(chr(92))[-1]} ===')
    try:
        conn = sqlite3.connect(f)
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [r[0] for r in cur.fetchall()]
        print(f'Tables: {tables}')
        for t in tables:
            cur.execute(f'SELECT COUNT(*) FROM "{t}"')
            count = cur.fetchone()[0]
            cur.execute(f'PRAGMA table_info("{t}")')
            cols = [r[1] for r in cur.fetchall()]
            print(f'  {t}: {count} rows, cols: {cols}')
            # Sample first row
            if count > 0:
                cur.execute(f'SELECT * FROM "{t}" LIMIT 1')
                row = cur.fetchone()
                if row:
                    # Don't print blob data
                    sample = []
                    for i, c in enumerate(cols):
                        val = row[i]
                        if isinstance(val, bytes):
                            sample.append(f'{c}=<blob {len(val)} bytes>')
                        else:
                            sample.append(f'{c}={val}')
                    print(f'    sample: {sample}')
        conn.close()
    except Exception as e:
        print(f'  ERROR: {e}')
