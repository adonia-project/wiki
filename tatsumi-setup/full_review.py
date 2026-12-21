import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Print ALL lines with ALL stations sorted by sequence
print("=== FULL LINE AUDIT ===\n")

for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    print(f"--- Line {lc} ({len(line_st)} stations) ---")
    for _, row in line_st.iterrows():
        sid = str(row.get('station_id', '')).strip()
        name = str(row.get('name_en', ''))
        seq = row.get('sequence', 0)
        ward = str(row.get('ward', ''))
        # Check for duplicate names across ALL lines (not just same line)
        all_same = stations[stations['name_en'].astype(str).str.strip() == name]
        lines_with = sorted(all_same['line_code'].astype(str).str.strip().unique())
        hub_tag = f" [HUB: {','.join(lines_with)}]" if len(lines_with) > 1 else ""
        print(f"  {sid:>6s}  {int(seq):3d}  {name:40s}  {ward}{hub_tag}")
    print()
