import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Fix 1: I04 Mizu-cho -> Mizu-cho (I)
print("=== FIX 1: Tag I04 ===")
for idx, row in stations.iterrows():
    if str(row.get('station_id', '')).strip() == 'I04' and str(row.get('line_code', '')).strip() == 'I':
        old = row['name_en']
        stations.at[idx, 'name_en'] = 'Mizu-cho (I)'
        print(f"  I04: '{old}' -> 'Mizu-cho (I)'")

# Fix 2: I23 "XX" -> new name
# It's in Minami ward, at the terminus of the I line
# Nearby: N25 "National Diet of Okaiken" (8m)
# This is a different station from the National Diet — it's the I line terminus in Minami
# Give it a proper name. It's in Minami ward near the National Diet area.
print("\n=== FIX 2: Rename I23 XX ===")
for idx, row in stations.iterrows():
    if str(row.get('station_id', '')).strip() == 'I23' and str(row.get('line_code', '')).strip() == 'I':
        old = row['name_en']
        # Name it something meaningful for the Minami terminus
        stations.at[idx, 'name_en'] = 'Minami-Sasame'
        stations.at[idx, 'name_jp'] = '南佐々目'
        print(f"  I23: '{old}' -> 'Minami-Sasame'")

# Print final I line
print("\n=== FINAL I LINE ===")
i_final = stations[stations['line_code'].astype(str).str.strip() == 'I'].sort_values('sequence')
for _, row in i_final.iterrows():
    sid = str(row['station_id']).strip()
    name = str(row.get('name_en', '')).strip()
    ward = str(row.get('ward', '')).strip()
    seq = int(row['sequence'])
    print(f"  {sid}  seq{seq:2d}  {name:50s}  {ward:15s}")

stations.to_file(path, driver='GPKG')
print("\nSaved")
