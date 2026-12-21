import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')

stations = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')

for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    names = [f"{row['name_en']} ({row['name_jp']})" for _, row in line_st.iterrows()]
    joined = ", ".join(names)
    print(f"{lc}: {len(names)} stations")
    print(f"  {joined}")
    print()
