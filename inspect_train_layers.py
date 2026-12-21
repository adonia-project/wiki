import sqlite3
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

base_dir = r"C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names"

shinkansen_stations_path = os.path.join(base_dir, "Shinkansen Stations.gpkg")
print(f"=== Inspecting {shinkansen_stations_path} ===")
con = sqlite3.connect(shinkansen_stations_path)
cur = con.cursor()
layers = cur.execute("SELECT table_name, data_type FROM gpkg_contents").fetchall()
print("Layers in Shinkansen Stations.gpkg:", layers)
for lyr, _ in layers:
    cols = [c[1] for c in cur.execute(f"PRAGMA table_info(\"{lyr}\")")]
    print(f"\nLayer '{lyr}' columns: {cols}")
    non_geom = [c for c in cols if c not in ('geom', 'geometry')]
    col_str = ", ".join(f'"{c}"' for c in non_geom)
    rows = cur.execute(f"SELECT {col_str} FROM \"{lyr}\"").fetchall()
    print(f"Total stations: {len(rows)}")
    for r in rows:
        print("  ", r)

print("\n=== Subfolders in Train Line Names ===")
for sub in ["Non OR Railways of Okaiken", "OR Railways"]:
    sub_path = os.path.join(base_dir, sub)
    if os.path.exists(sub_path):
        print(f"\n[{sub}]:")
        for item in os.listdir(sub_path):
            print(f"  * {item}")
