import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Tag all K line hub stations with (K) if they don't already have it
# Hub stations are: K04, K06, K07, K10, K12, K15, K16, K17
# Already tagged: K11 Suminoe (K), K14 Uramachi (K)

tag_sids = ['K04', 'K06', 'K07', 'K10', 'K12', 'K15', 'K16', 'K17']

print("=== TAGGING K LINE HUBS ===")
for idx, row in stations.iterrows():
    sid = str(row.get('station_id', '')).strip()
    lc = str(row.get('line_code', '')).strip()
    if lc != 'K':
        continue
    name = str(row.get('name_en', '')).strip()
    if ' (K)' in name:
        continue  # already tagged
    if sid in tag_sids:
        new_name = f"{name} (K)"
        stations.at[idx, 'name_en'] = new_name
        print(f"  {sid}: {name} -> {new_name}")

# Print final K line
print("\n=== FINAL K LINE ===")
k_final = stations[stations['line_code'].astype(str).str.strip() == 'K'].sort_values('sequence')
for _, row in k_final.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:50s}  {ward}")

stations.to_file(path, driver='GPKG')
print("\nSaved")
