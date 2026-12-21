import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

print("=== ALL STATION IDs BY LINE ===")
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    ids = [str(row['station_id']).strip() for _, row in line_st.iterrows()]
    print(f"\n  Line {lc} ({len(ids)} stations):")
    # Show non-standard IDs (not just LC + number)
    for sid in ids:
        # Standard format: line code + 2-digit number
        expected_prefix = lc
        if not sid.startswith(expected_prefix) or not sid[1:].lstrip('0').isdigit():
            print(f"    WEIRD: {sid}")
        elif len(sid) > 3:  # More than just LC + 2 digits
            print(f"    LONG: {sid}")
    # Print all IDs compactly
    print(f"    IDs: {', '.join(ids)}")
