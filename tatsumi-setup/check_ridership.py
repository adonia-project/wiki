import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')
base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
ridership = gpd.read_file(base + r'\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg')

print('=== EXISTING RIDERSHIP MODEL ===')
print(f'Total rows: {len(ridership)}')
print(f'By system:')
for sys_name in ridership['system'].unique():
    subset = ridership[ridership['system'] == sys_name]
    total = subset['daily_ridership'].sum()
    print(f'  {sys_name}: {len(subset)} stations, total daily ridership: {total:,.0f}')
print(f'Grand total daily ridership: {ridership["daily_ridership"].sum():,.0f}')
print()

# Check for station names that changed
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
metro_names = set()
for _, r in metro.iterrows():
    metro_names.add(str(r['name_en']).strip())

old_names = []
for _, r in ridership.iterrows():
    name = str(r['name']).strip()
    if r['system'] == 'Metro' and name not in metro_names:
        old_names.append(name)

if old_names:
    print(f'Stale Metro station names in ridership: {len(set(old_names))}')
    for n in sorted(set(old_names)):
        print(f'  {n}')
else:
    print('All Metro station names in ridership are current.')

# Check for renamed stations
renamed = ['Mashita', 'Nami', 'Asahijima', 'Minami', 'Ishite', 'Inoko', 'Uramachi', 'Byakudou-cho', 'Byakudou-machi', 'Mizu-cho']
for old in renamed:
    matches = ridership[ridership['name'].str.contains(old, case=False, na=False)]
    if len(matches) > 0:
        print(f'  Found old name "{old}": {len(matches)} rows')

# Show the model columns and a few examples
print('\n=== MODEL STRUCTURE ===')
print(f'Columns: {ridership.columns.tolist()}')
print(f'\nSample rows:')
print(ridership[['name','system','n_lines','daily_ridership','local_ridership','hub_bonus','catchment_pop','d_center_km']].head(5).to_string())
print(f'\nRidership stats:')
print(f'  Min: {ridership["daily_ridership"].min():,.0f}')
print(f'  Max: {ridership["daily_ridership"].max():,.0f}')
print(f'  Mean: {ridership["daily_ridership"].mean():,.0f}')
print(f'  Median: {ridership["daily_ridership"].median():,.0f}')
