import geopandas as gpd
import sys, re
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)
stations = stations.sort_values(['line_code', 'sequence'])

issues = []

for _, row in stations.iterrows():
    lc = str(row.get('line_code', '')).strip()
    seq = int(row.get('sequence', 0))
    name = str(row.get('name_en', '')).strip()
    jp = str(row.get('name_jp', '')).strip()
    
    if 'Airport' in name and '空港' not in jp:
        issues.append((lc, seq, name, jp, 'AIRPORT - no 空港'))
    if 'Terminal' in name and 'ターミナル' not in jp:
        issues.append((lc, seq, name, jp, 'TERMINAL - no ターミナル'))
    if ('Daigaku' in name or 'University' in name) and '大学' not in jp:
        issues.append((lc, seq, name, jp, 'UNIVERSITY - no 大学'))
    if 'Center' in name and 'センター' not in jp and '中央' not in jp:
        issues.append((lc, seq, name, jp, 'CENTER - no センター/中央'))
    if 'Park' in name and '公園' not in jp:
        issues.append((lc, seq, name, jp, 'PARK - no 公園'))
    if 'Museum' in name and '博物館' not in jp:
        issues.append((lc, seq, name, jp, 'MUSEUM - no 博物館'))
    if 'City Hall' in name and '市役所' not in jp:
        issues.append((lc, seq, name, jp, 'CITY HALL - no 市役所'))
    if 'National Diet' in name and '国会' not in jp:
        issues.append((lc, seq, name, jp, 'DIET - no 国会'))
    if 'Stadium' in name and '体育館' not in jp and '競技場' not in jp:
        issues.append((lc, seq, name, jp, 'STADIUM - no 体育館/競技場'))

# Cross-line kanji sharing
kanji_to_stations = defaultdict(list)
for _, row in stations.iterrows():
    lc = str(row.get('line_code', '')).strip()
    name = str(row.get('name_en', '')).strip()
    jp = str(row.get('name_jp', '')).strip()
    kanji_to_stations[jp].append((lc, name))

for jp, station_list in kanji_to_stations.items():
    if len(station_list) > 1:
        base_names = [re.sub(r'\s*\([A-Z]\)\s*$', '', n).strip() for lc, n in station_list]
        unique_bases = set(base_names)
        if len(unique_bases) > 1:
            detail = ', '.join([f"{lc} {name}" for lc, name in station_list])
            issues.append(('', 0, detail, jp, 'CROSS-LINE SHARING'))

print(f"=== GIS KANJI AUDIT: {len(issues)} ISSUES ===\n")
for lc, seq, name, jp, issue in issues:
    print(f"  {lc:2s} s{seq:02d}  {name:50s}  kanji: {jp:20s}  -> {issue}")

print(f"\nTotal stations: {len(stations)}, Issues: {len(issues)}")
