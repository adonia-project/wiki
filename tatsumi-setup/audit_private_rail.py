import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS.gpkg'
gdf = gpd.read_file(path, layer='01_OKAMI PRIVATE RAILWAYS')

# Group by company
companies = {}
for _, row in gdf.iterrows():
    name = str(row.get('line_name', '')).strip()
    geom = row.geometry
    coords = list(geom.coords)
    length = 0
    for i in range(len(coords)-1):
        dx = (coords[i+1][0] - coords[i][0]) * 106.5
        dy = (coords[i+1][1] - coords[i][1]) * 111.0
        length += math.sqrt(dx**2 + dy**2)
    
    # Determine company
    if 'Fukukyu' in name:
        company = 'Fukukyu (福急)'
    elif 'Akitetsu' in name:
        company = 'Akitetsu (秋鉄)'
    elif 'Yometsu' in name or 'Yometetsu' in name:
        company = 'Yometsu (米電)'
    elif 'Sanshi' in name:
        company = 'Sanshi (三市?)'
    elif 'Tokuden' in name:
        company = 'Tokuden (徳電)'
    elif 'Okaden' in name:
        company = 'Okaden (岡電)'
    elif 'Toukai' in name:
        company = 'Toukai (東海)'
    elif 'Matsubara' in name or 'Matsuden' in name:
        company = 'Matsuden (松電)'
    else:
        company = '???'
    
    if company not in companies:
        companies[company] = []
    companies[company].append({
        'name': name,
        'length': length,
        'start': (coords[0][0], coords[0][1]),
        'end': (coords[-1][0], coords[-1][1]),
        'vertices': len(coords)
    })

print("=== PRIVATE RAILWAY COMPANIES IN OKAMI ===\n")
total_lines = 0
total_km = 0
for company in sorted(companies.keys()):
    lines = companies[company]
    company_km = sum(l['length'] for l in lines)
    total_lines += len(lines)
    total_km += company_km
    print(f"  {company}: {len(lines)} lines, ~{company_km:.0f}km total")
    for l in lines:
        print(f"    {l['name']:45s}  {l['length']:5.1f}km  ({l['start'][0]:.4f}, {l['start'][1]:.4f}) -> ({l['end'][0]:.4f}, {l['end'][1]:.4f})")
    print()

print(f"\n  TOTAL: {total_lines} lines, ~{total_km:.0f}km across {len(companies)} companies")

# Compare with real Osaka
print(f"\n=== COMPARISON WITH REAL OSAKA ===")
print(f"  Osaka: 5 major companies, ~938km total")
print(f"    Hankyu:  153km, 5 lines")
print(f"    Hanshin:  44km, 3 lines")
print(f"    Keihan:   91km, 7 lines")
print(f"    Nankai:  154km, 2 lines")
print(f"    Kintetsu: ~500km (multi-city)")
print(f"  Okami: {len(companies)} companies, ~{total_km:.0f}km total, {total_lines} lines")
