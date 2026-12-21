import geopandas as gpd
import json
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Extract just M and T line data (smaller chunks)
for lc in ['M', 'T']:
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    print(f"\n=== LINE {lc} ===")
    for _, row in line_st.iterrows():
        seq = int(row['sequence'])
        name = str(row.get('name_en', '')).strip()
        jp = str(row.get('name_jp', '')).strip()
        ward = str(row.get('ward', '')).strip()
        print(f"{seq}|{name}|{jp}|{ward}")
