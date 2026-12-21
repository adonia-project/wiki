import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Fix 岡見 -> 大紙
print("=== FIXING 岡見 -> 大紙 ===\n")
for idx, row in stations.iterrows():
    name_jp = str(row.get('name_jp', '')).strip()
    if '岡見' in name_jp:
        new_jp = name_jp.replace('岡見', '大紙')
        name_en = str(row.get('name_en', '')).strip()
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        stations.at[idx, 'name_jp'] = new_jp
        print(f"  {line:40s} s{seq:02d}  {name_en:30s}  {name_jp} -> {new_jp}")

# Now check what table fields exist and which are empty/incomplete
print("\n=== TABLE FIELD AUDIT ===\n")
cols = [c for c in stations.columns if c != 'geometry']
print(f"  Columns: {cols}")

# Check fill rate for each column
for col in cols:
    total = len(stations)
    filled = stations[col].notna().sum()
    empty = total - filled
    print(f"  {col:30s}  filled={filled:3d}/{total}  empty={empty:3d}")

# Show sample rows with empty fields
print("\n=== SAMPLE ROWS WITH EMPTY FIELDS ===\n")
for col in cols:
    empty_mask = stations[col].isna()
    if empty_mask.any():
        empty_rows = stations[empty_mask].head(5)
        for _, row in empty_rows.iterrows():
            name = str(row.get('name_en', '')).strip()
            line = str(row.get('line_name', '')).strip()
            seq = int(row.get('sequence', 0))
            print(f"  {col:30s}  empty  {line:40s} s{seq:02d}  {name}")

# Show all columns for a sample station
print("\n=== SAMPLE FULL ROW ===\n")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name == 'Okami Chuo':
        for col in cols:
            print(f"  {col:30s}  = {row[col]}")
        break

# Show another sample
print()
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if name == 'Tokuyama':
        for col in cols:
            print(f"  {col:30s}  = {row[col]}")
        break

stations.to_file(path, layer='OR Stations', driver='GPKG')
print(f"\nSaved. {len(stations)} stations")
