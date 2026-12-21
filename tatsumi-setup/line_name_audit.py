import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
lines = gpd.read_file(lines_path, layer='Pkami Metro')

print("=== LINE NAME & KANJI AUDIT ===\n")
print(f"{'Code':4s} {'Name':30s} {'Letter':7s} {'Color':10s} {'Columns'}")
print("-" * 120)

for col in lines.columns:
    if col != 'geometry':
        pass

print(f"\nAll columns: {lines.columns.tolist()}\n")

for _, row in lines.iterrows():
    lc = str(row.get('letter code', row.get('letter_code', row.get('line_code', '')))).strip()
    name = str(row.get('Name', row.get('name', row.get('name_en', '')))).strip()
    color = str(row.get('line_color', '')).strip()
    
    # Print all non-geometry fields
    fields = {}
    for col in lines.columns:
        if col != 'geometry':
            val = str(row[col]).strip()
            fields[col] = val
    
    print(f"\nLine {lc}:")
    for k, v in fields.items():
        print(f"  {k}: {v}")
