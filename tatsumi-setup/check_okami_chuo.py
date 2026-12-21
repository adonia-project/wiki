import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

print("=== OKAMI CHUO INSTANCES ===")
for _, row in stations.iterrows():
    if 'Okami Chuo' in str(row.get('name_en', '')):
        sid = row['station_id']
        lc = row['line_code']
        seq = row['sequence']
        name = row['name_en']
        print(f"  {sid} line {lc} seq {seq}: {name}")

print("\n=== ALL DUPLICATES ON SAME LINE ===")
found = False
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc]
    dups = line_st[line_st.duplicated(subset=['name_en'], keep=False)]
    if len(dups) > 0:
        found = True
        for _, row in dups.sort_values('name_en').iterrows():
            print(f"  {lc}: {row['name_en']} ({row['station_id']}) seq={row['sequence']}")
if not found:
    print("  None!")

print(f"\nTotal: {len(stations)} stations")
