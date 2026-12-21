import pyogrio
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

base_dir = r"C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names"

for item in os.listdir(base_dir):
    full_path = os.path.join(base_dir, item)
    if item.endswith(('.gpkg', '.gdb')):
        try:
            layers = pyogrio.list_layers(full_path)
            print(f"\n=== {item} ===")
            for lyr, geom_type in layers:
                df = pyogrio.read_dataframe(full_path, layer=lyr)
                print(f"  Layer '{lyr}' ({geom_type}, {len(df)} rows): cols = {list(df.columns)}")
                if 'Name' in df.columns:
                    print("  Names:", df['Name'].tolist()[:20])
                elif 'name' in df.columns:
                    print("  Names:", df['name'].tolist()[:20])
                else:
                    print("  Sample row:", df.iloc[0].to_dict() if len(df) > 0 else "empty")
        except Exception as e:
            print(f"Error inspecting {item}: {e}")
