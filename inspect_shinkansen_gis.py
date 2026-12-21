import sqlite3
import os

train_model_dir = r'B:\02_GIT CONNECTED\map\train_model'
gpkg_files = [f for f in os.listdir(train_model_dir) if f.endswith('.gpkg')]
print("Files in train_model:", gpkg_files)

# Inspect shinkansen_stations_v3.gpkg (or latest)
for target in ['shinkansen_stations_v3.gpkg', 'shinkansen_stations.gpkg', 'shinkansen_network.gpkg']:
    p = os.path.join(train_model_dir, target)
    if os.path.exists(p):
        print(f"\n================ {target} ================")
        con = sqlite3.connect(p)
        cur = con.cursor()
        layers = cur.execute("SELECT table_name, data_type FROM gpkg_contents").fetchall()
        print("Layers:", layers)
        for lyr, _ in layers:
            cols = [c[1] for c in cur.execute(f"PRAGMA table_info(\"{lyr}\")")]
            print(f"Layer '{lyr}' cols: {cols}")
            non_geom_cols = [c for c in cols if c not in ('geom', 'geometry')]
            col_str = ", ".join(f'"{c}"' for c in non_geom_cols)
            rows = cur.execute(f"SELECT {col_str} FROM \"{lyr}\"").fetchall()
            print(f"Total rows: {len(rows)}")
            for r in rows:
                print("  ", r)
