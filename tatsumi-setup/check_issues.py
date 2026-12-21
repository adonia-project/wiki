import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

issues = []
for idx, row in stations.iterrows():
    name = str(row.get('name_en', ''))
    sid = str(row.get('station_id', ''))
    if 'Intersection' in name or 'End' in name:
        issues.append(f'HUB: {sid} {name}')
    if 'Unknown' in name:
        issues.append(f'UNKNOWN: {sid} {name}')

dupes = stations[stations.duplicated(subset=['station_id'], keep=False)]
if len(dupes) > 0:
    for _, row in dupes.sort_values('station_id').iterrows():
        issues.append(f'DUP-ID: {row["station_id"]} {row["name_en"]}')

dupes_names = stations[stations.duplicated(subset=['line_code', 'name_en'], keep=False)]
if len(dupes_names) > 0:
    for _, row in dupes_names.sort_values(['line_code', 'name_en']).iterrows():
        issues.append(f'DUP-NAME: {row["line_code"]} {row["name_en"]}')

if issues:
    print(f'Found {len(issues)} issues:')
    for i in issues:
        print(f'  {i}')
else:
    print('No issues found!')
