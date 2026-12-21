import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

db_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'

conn = sqlite3.connect(db_path)
cur = conn.cursor()

# List all triggers
cur.execute("SELECT name, sql FROM sqlite_master WHERE type='trigger'")
triggers = cur.fetchall()
print(f"Triggers: {len(triggers)}")
for t in triggers:
    print(f"  {t[0]}")
    print(f"    {t[1][:200]}")

conn.close()
