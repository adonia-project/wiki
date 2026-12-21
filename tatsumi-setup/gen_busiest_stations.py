import sys, json
sys.stdout.reconfigure(encoding='utf-8')
import geopandas as gpd

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Load ridership data
r = gpd.read_file(base + r'\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg')

# Load station data for line info
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')

# Load ward data
wards = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg')

# ============================================================
# Build line info per station
# ============================================================

# OR lines per station
or_lines = {}
for _, s in or_s.iterrows():
    name = str(s.get('name_en', '')).strip()
    line = str(s.get('line_name', '')).strip().replace('OR ', '')
    if name and line:
        if name not in or_lines:
            or_lines[name] = set()
        or_lines[name].add(line)

# Private lines per station
priv_lines = {}
for _, s in priv.iterrows():
    name = str(s.get('name_en', '')).strip()
    line = str(s.get('line_name', '')).strip()
    if name and line:
        if name not in priv_lines:
            priv_lines[name] = set()
        priv_lines[name].add(line)

# Metro lines per station
metro_lines = {}
for _, s in metro.iterrows():
    name = str(s.get('name_en', '')).strip()
    line_code = str(s.get('line_code', '')).strip()
    ward = str(s.get('ward', '')).strip()
    if name and line_code:
        if name not in metro_lines:
            metro_lines[name] = {'lines': set(), 'ward': ward}
        metro_lines[name]['lines'].add(line_code)

# Spatial join for ward assignment
from shapely.geometry import Point
or_okami = or_s[or_s['municipality'] == 'Okami']
or_in_wards = gpd.sjoin(or_okami, wards[['ward', 'geometry']].to_crs(or_okami.crs), how='left', predicate='within')
or_ward = {}
for _, row in or_in_wards.iterrows():
    name = str(row.get('name_en', '')).strip()
    w = str(row.get('ward_right', row.get('ward', ''))).strip()
    if name and w and w != 'None' and w != 'nan':
        or_ward[name] = w

# ============================================================
# Aggregate ridership by station name
# ============================================================

# Group by name, sum daily_ridership, track by system
stations = {}
for _, row in r.iterrows():
    name = str(row.get('name', '')).strip()
    if not name or name == 'None':
        continue
    system = str(row.get('system', '')).strip()
    daily = int(row.get('daily_ridership', 0))
    area = str(row.get('area_name', '')).strip()
    pref = str(row.get('prefecture', '')).strip()
    
    if name not in stations:
        stations[name] = {
            'name': name,
            'or': 0, 'metro': 0, 'private': 0,
            'area': area, 'prefecture': pref,
            'or_lines': set(), 'metro_lines': set(), 'priv_lines': set(),
            'n_lines': 0,
        }
    
    if system == 'OR':
        stations[name]['or'] += daily
        if name in or_lines:
            stations[name]['or_lines'].update(or_lines[name])
    elif system == 'Metro':
        stations[name]['metro'] += daily
        if name in metro_lines:
            stations[name]['metro_lines'].update(metro_lines[name]['lines'])
    elif system == 'Private':
        stations[name]['private'] += daily
        if name in priv_lines:
            stations[name]['priv_lines'].update(priv_lines[name])
    
    stations[name]['n_lines'] = max(stations[name]['n_lines'], int(row.get('n_lines', 0)))

# Calculate total and annual
for name, s in stations.items():
    s['total_daily'] = s['or'] + s['metro'] + s['private']
    s['total_annual_m'] = s['total_daily'] * 365 / 1_000_000
    s['or_annual_m'] = s['or'] * 365 / 1_000_000
    s['metro_annual_m'] = s['metro'] * 365 / 1_000_000
    s['private_annual_m'] = s['private'] * 365 / 1_000_000

# Sort by total daily ridership
sorted_stations = sorted(stations.values(), key=lambda x: x['total_daily'], reverse=True)

# ============================================================
# Determine ward for each station
# ============================================================
for s in sorted_stations:
    name = s['name']
    # Try metro ward first
    if name in metro_lines:
        s['ward'] = metro_lines[name].get('ward', '')
    elif name in or_ward:
        s['ward'] = or_ward[name]
    elif name in priv_lines:
        # Check private ward
        priv_match = priv[priv['name_en'] == name]
        if len(priv_match) > 0:
            w = str(priv_match.iloc[0].get('ward', '')).strip()
            s['ward'] = w if w and w != 'None' else ''
        else:
            s['ward'] = ''
    else:
        s['ward'] = s.get('area', '')
    
    if not s['ward'] or s['ward'] == 'None':
        s['ward'] = s.get('area', '')

# ============================================================
# Build all lines string
# ============================================================
for s in sorted_stations:
    all_lines = set()
    all_lines.update(s['or_lines'])
    all_lines.update(s['metro_lines'])
    all_lines.update(s['priv_lines'])
    s['all_lines'] = sorted(all_lines)
    s['n_all_lines'] = len(all_lines)

# ============================================================
# Print summary
# ============================================================
print(f"Total unique stations: {len(sorted_stations)}")
print(f"Stations with >0 ridership: {len([s for s in sorted_stations if s['total_daily'] > 0])}")
print(f"\nTop 50 stations:\n")
print(f"{'Rank':>4s}  {'Station':<25s} {'Ward':<15s} {'Daily':>10s} {'Annual M':>9s}  {'OR M':>7s} {'Metro M':>8s} {'Priv M':>7s}  {'Lines':>3s}")
print("-" * 120)

for i, s in enumerate(sorted_stations[:50], 1):
    print(f"{i:>4d}  {s['name']:<25s} {s['ward']:<15s} {s['total_daily']:>10,} {s['total_annual_m']:>8.1f}  {s['or_annual_m']:>6.1f} {s['metro_annual_m']:>7.1f} {s['private_annual_m']:>6.1f}  {s['n_all_lines']:>3d}")

# ============================================================
# Generate wiki table
# ============================================================
# Filter: only stations with >10,000 daily (threshold for inclusion)
# For the wiki article, we'll list all stations with >30 million annual (≈82,000 daily)
threshold_daily = 50000  # ~18.25M annual — lower threshold since Okami is smaller than Tokyo
top = [s for s in sorted_stations if s['total_daily'] >= threshold_daily]

print(f"\n\nStations with >= {threshold_daily:,} daily: {len(top)}")

# Generate wiki markup
wiki = """{{Short description|Busiest railway stations in Okami, Okaiken}}
'''This is a list of the busiest [[railway station]]s in [[Okami]], the capital of [[Okaiken]], ranked by total annual passenger entries and exits across all operators. Figures are based on [[Okaiken Railways|OR Harujima]], [[Okami Metro]], and private railway ridership data for FY2025.

Unlike many major cities, Okami's railway system is not operated by a single entity. The figures below combine data from all three categories of operators—[[Okaiken Railways|OR]], [[Okami Metro]], and private railways—to show the total passenger volume at each station. Where multiple operators serve the same station complex, their figures are combined. Transfers between operators within the same station complex are counted separately by each operator and are not deducted.

The busiest station in Okami is [[Okami Chuo Station|Okami Chūō]], which handles approximately 1.26 million combined daily passengers across OR, Metro, and private railway platforms. This makes it the busiest station in Okaiken and one of the busiest in Adonia.

==List==

{| class="wikitable sortable" style="margin:auto; text-align:right;"
|-
! Rank
! style="text-align:left;" | Station
! style="text-align:left;" | Ward
! style="text-align:left;" | Operator(s)
! style="text-align:left;" | Lines served
! Annual passengers<br>(millions)
! Daily passengers
! colspan="3" | Breakdown (millions per year)
|-
! colspan="8" |
! [[Okami Metro|Metro]]
! [[Okaiken Railways|OR]]
! Private
|-
"""

for i, s in enumerate(top, 1):
    # Determine operators
    ops = []
    if s['or'] > 0:
        ops.append("OR")
    if s['metro'] > 0:
        ops.append("Metro")
    if s['private'] > 0:
        ops.append("Private")
    ops_str = ", ".join(ops)
    
    # Lines served
    lines_str = ", ".join(s['all_lines']) if s['all_lines'] else ""
    # Truncate if too long
    if len(lines_str) > 80:
        lines_str = lines_str[:77] + "..."
    
    ward = s['ward'] if s['ward'] and s['ward'] != 'None' else "—"
    
    # Format numbers
    annual = f"{s['total_annual_m']:.1f}"
    daily = f"{s['total_daily']:,}"
    metro_m = f"{s['metro_annual_m']:.1f}" if s['metro'] > 0 else "—"
    or_m = f"{s['or_annual_m']:.1f}" if s['or'] > 0 else "—"
    priv_m = f"{s['private_annual_m']:.1f}" if s['private'] > 0 else "—"
    
    wiki += f"|-\n"
    wiki += f"| {i}\n"
    wiki += f"| style=\"text-align:left;\" | '''{s['name']}'''\n"
    wiki += f"| style=\"text-align:left;\" | {ward}\n"
    wiki += f"| style=\"text-align:left;\" | {ops_str}\n"
    wiki += f"| style=\"text-align:left;\" | {lines_str}\n"
    wiki += f"| {annual}\n"
    wiki += f"| {daily}\n"
    wiki += f"| {metro_m}\n"
    wiki += f"| {or_m}\n"
    wiki += f"| {priv_m}\n"

wiki += """|}

==Notes==
* Figures represent FY2025 estimated ridership. "Annual passengers" is calculated as daily ridership × 365.
* Where multiple operators serve the same station complex (e.g., [[Okami Chuo Station|Okami Chūō]] is served by OR, Metro, and private railways), their figures are combined into a single entry.
* Transfers between operators within the same station complex are counted separately by each operator and are not deducted from the totals.
* "[[Okaiken Railways|OR]]" includes all OR conventional line services. Shinkansen passengers are not included in the OR column.
* "Private" includes all 14 private railway operators serving the Okami metropolitan area.
* Stations with fewer than approximately 50,000 daily passengers are not listed.

==See also==
* [[Urban transport in Okami]]
* [[Okami Metro]]
* [[Okaiken Railways]]
* [[List of Okami Metro stations]]
* [[List of busiest railway stations in Adonia]]

==References==
{{reflist}}

{{Transport in Okaiken}}

[[Category:Rail transport in Okami| ]]
[[Category:Lists of railway stations in Okaiken|Okami]]
[[Category:Transport in Okami| ]]
"""

# Write to file
out_path = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\List of busiest stations in Okami.mediawiki'
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(wiki)

print(f"\nWiki article written to: {out_path}")
print(f"Total stations in table: {len(top)}")
print(f"\nFirst 2000 chars of wiki markup:")
print(wiki[:2000])
