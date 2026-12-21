import geopandas as gpd
import sys
import re
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

line_codes = sorted([lc for lc in stations['line_code'].astype(str).str.strip().unique() if lc and lc not in ('None', 'nan')])
total = 0
issues = []

print("=== FINAL KANJI AUDIT — ALL LINES ===\n")

for lc in line_codes:
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    print(f"--- Line {lc} ({len(line_st)} stations) ---")
    for _, row in line_st.iterrows():
        sid = str(row.get('station_id', '')).strip()
        name_en = str(row.get('name_en', '')).strip()
        name_jp = str(row.get('name_jp', '')).strip() if 'name_jp' in row else ''
        total += 1
        
        # Check for issues
        has_issue = False
        issue_type = ""
        
        if name_jp in ('None', '', 'nan'):
            has_issue = True
            issue_type = "NO KANJI"
        elif re.search(r'[a-zA-Z]', name_jp):
            has_issue = True
            issue_type = f"ROMAJI IN KANJI: '{name_jp}'"
        elif re.search(r'[0-9]', name_jp) and 'ターミナル' not in name_jp:
            has_issue = True
            issue_type = f"NON-CJK CHARS: '{name_jp}'"
        
        if has_issue:
            issues.append((lc, sid, name_en, name_jp, issue_type))
            print(f"  {sid:6s}  {name_en:50s}  *** {issue_type} ***")
        else:
            print(f"  {sid:6s}  {name_en:50s}  {name_jp}")
    print()

print(f"\n=== SUMMARY ===")
print(f"  Total stations: {total}")
print(f"  Total lines: {len(line_codes)}")
print(f"  Issues found: {len(issues)}")
if issues:
    print(f"\n  ISSUES:")
    for lc, sid, name_en, name_jp, issue in issues:
        print(f"    {lc} {sid} '{name_en}': {issue}")
else:
    print(f"  All kanji fields are valid CJK!")
