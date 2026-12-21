import geopandas as gpd
import sys
import statistics
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

t_stations = stations[stations['line_code'].astype(str).str.strip() == 'T'].sort_values('sequence')
spacings = []
coords_list = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in t_stations.iterrows()]
for i in range(len(coords_list)-1):
    dx = coords_list[i+1][0] - coords_list[i][0]
    dy = coords_list[i+1][1] - coords_list[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    spacings.append((coords_list[i][2], coords_list[i+1][2], coords_list[i][3], coords_list[i+1][3], dist_m))

min_sp = min(s[4] for s in spacings)
max_sp = max(s[4] for s in spacings)
avg_sp = statistics.mean(s[4] for s in spacings)
median_sp = statistics.median(s[4] for s in spacings)

print(f"=== T LINE (CURRENT) ===")
print(f"  Stations: {len(t_stations)}")
print(f"  Min spacing: {min_sp:.0f}m")
print(f"  Max spacing: {max_sp:.0f}m")
print(f"  Avg spacing: {avg_sp:.0f}m")
print(f"  Median spacing: {median_sp:.0f}m")

# Tightest gaps
print(f"\n  Tightest gaps:")
for name1, name2, sid1, sid2, dist in sorted(spacings, key=lambda x: x[4])[:5]:
    print(f"    {sid1} {name1} -> {sid2} {name2}: {dist:.0f}m")

# Train classification
# 4-car (80m): min 250m
# 5-car (100m): min 300m
# 6-car (120m): min 350m
# 8-car (160m): min 450m
# 10-car (200m): min 550m
print(f"\n  Min spacing {min_sp:.0f}m:")
if min_sp >= 550:
    print(f"    -> 10-car (200m)")
elif min_sp >= 450:
    print(f"    -> 8-car (160m)")
elif min_sp >= 350:
    print(f"    -> 6-car (120m)")
elif min_sp >= 300:
    print(f"    -> 5-car (100m)")
elif min_sp >= 250:
    print(f"    -> 4-car (80m)")
else:
    print(f"    -> people mover")

# But: the tight section is only 3 stations. The rest of the line is 500-1900m.
# Check what % of gaps are under 400m
tight_count = sum(1 for s in spacings if s[4] < 400)
print(f"\n  Gaps under 400m: {tight_count}/{len(spacings)} ({100*tight_count/len(spacings):.0f}%)")
print(f"  Gaps under 500m: {sum(1 for s in spacings if s[4] < 500)}/{len(spacings)}")
