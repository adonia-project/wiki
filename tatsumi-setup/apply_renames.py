import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# 1. Metro: Rename N27 and H7
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')

# N27: Byakudou-cho (N) -> Tama-Byakudou
mask_n27 = (metro['line_code'] == 'N') & (metro['sequence'] == 27)
if len(metro[mask_n27]) > 0:
    idx = metro[mask_n27].index[0]
    old = metro.at[idx, 'name_en']
    metro.at[idx, 'name_en'] = 'Tama-Byakudou'
    print(f"  N27: '{old}' -> 'Tama-Byakudou'")

# H7: Byakudou-machi (H) -> Terao Tabata
mask_h7 = (metro['line_code'] == 'H') & (metro['sequence'] == 7)
if len(metro[mask_h7]) > 0:
    idx = metro[mask_h7].index[0]
    old = metro.at[idx, 'name_en']
    metro.at[idx, 'name_en'] = 'Terao Tabata'
    print(f"  H7:  '{old}' -> 'Terao Tabata'")

metro.to_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg', driver='GPKG')
print("  Metro saved")

# 2. OR: Delete Tobeguchi seq 7 from OR Minato Line
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')
mask_del = (or_s['line_name'] == 'OR Minato Line') & (or_s['sequence'] == 7)
to_delete = or_s[mask_del]
if len(to_delete) > 0:
    print(f"\n  Deleting OR Minato Line seq 7: '{to_delete.iloc[0]['name_en']}'")
    or_s = or_s[~mask_del].copy()
    # Reindex sequences for Minato Line (seq 7 was deleted, so seq 8+ shift down by 1)
    minato_mask = or_s['line_name'] == 'OR Minato Line'
    minato_stations = or_s[minato_mask].copy()
    minato_stations = minato_stations.sort_values('sequence')
    # Shift sequences: anything > 7 gets -1
    for idx, row in minato_stations.iterrows():
        if row['sequence'] > 7:
            or_s.at[idx, 'sequence'] = row['sequence'] - 1
            print(f"    Reindexed seq {int(row['sequence'])} -> {int(row['sequence'])-1}: '{row['name_en']}'")
    
    or_s.to_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations', driver='GPKG')
    print("  OR saved")
else:
    print("\n  No OR Minato Line seq 7 found to delete")

# Verify
print("\n=== VERIFICATION ===")
metro2 = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
n27 = metro2[(metro2['line_code'] == 'N') & (metro2['sequence'] == 27)]
h7 = metro2[(metro2['line_code'] == 'H') & (metro2['sequence'] == 7)]
print(f"  N27: {n27.iloc[0]['name_en'] if len(n27) else 'NOT FOUND'}")
print(f"  H7:  {h7.iloc[0]['name_en'] if len(h7) else 'NOT FOUND'}")

or2 = gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations')
minato2 = or2[or2['line_name'] == 'OR Minato Line'].sort_values('sequence')
print(f"  OR Minato Line: {len(minato2)} stations")
for _, r in minato2.iterrows():
    print(f"    seq={int(r['sequence'])}  {r['name_en']}")
