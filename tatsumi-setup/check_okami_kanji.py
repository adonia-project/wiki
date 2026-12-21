import geopandas as gpd
import sys, re
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

# Check all stations with "Okami" in the English name — kanji should use 大紙
print("=== OKAMI STATIONS — KANJI CHECK ===\n")
for _, row in stations.iterrows():
    name_en = str(row.get('name_en', '')).strip()
    name_jp = str(row.get('name_jp', '')).strip()
    if 'okami' in name_en.lower() or 'Okami' in name_en:
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        has_okami_kanji = '大紙' in name_jp
        status = "OK" if has_okami_kanji else "*** NEEDS FIX ***"
        print(f"  {line:40s} s{seq:02d}  {name_en:30s}  {name_jp:20s}  {status}")

# Also check all other stations — make sure none use 岡見 when they should use 大紙
# (岡見 was a wrong kanji we might have used)
print("\n=== CHECKING FOR 岡見 (wrong kanji) ===\n")
for _, row in stations.iterrows():
    name_jp = str(row.get('name_jp', '')).strip()
    if '岡見' in name_jp:
        name_en = str(row.get('name_en', '')).strip()
        line = str(row.get('line_name', '')).strip()
        seq = int(row.get('sequence', 0))
        print(f"  {line:40s} s{seq:02d}  {name_en:30s}  {name_jp:20s}  *** 岡見 should be 大紙 ***")
