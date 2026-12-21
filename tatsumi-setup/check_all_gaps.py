import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

print("=== ALL LINES — STATIONS TOO FAR APART (>4000m) ===\n")

for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    coords = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id'], row.get('ward','?')) for _, row in line_st.iterrows()]
    
    gaps = []
    for i in range(len(coords)-1):
        dx = coords[i+1][0] - coords[i][0]
        dy = coords[i+1][1] - coords[i][1]
        dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
        if dist_m > 4000:
            gaps.append((i, dist_m))
    
    if gaps:
        print(f"--- Line {lc} ({len(line_st)} stations) ---")
        for i, dist in gaps:
            print(f"  {coords[i][3]} {coords[i][2]} ({coords[i][4]})")
            print(f"    -> {coords[i+1][3]} {coords[i+1][2]} ({coords[i+1][4]})")
            print(f"    GAP: {dist:.0f}m")
            print()

print("=== SUMMARY ===")
total_gaps = 0
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    coords = [(row.geometry.x, row.geometry.y) for _, row in line_st.iterrows()]
    for i in range(len(coords)-1):
        dx = coords[i+1][0] - coords[i][0]
        dy = coords[i+1][1] - coords[i][1]
        dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
        if dist_m > 4000:
            total_gaps += 1
print(f"Total gaps >4000m: {total_gaps}")
