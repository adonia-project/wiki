import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

or_lines = gpd.read_file(base + r'\OR Railways\Okami City Netwrok.gpkg')
metro_lines = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg', layer='00_OKAMI METRO')
priv_lines = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS.gpkg', layer='01_OKAMI PRIVATE RAILWAYS')

all_lines = []
for _, row in or_lines.iterrows():
    all_lines.append({'name': str(row.get('Line Name', '')).strip(), 'system': 'OR', 'geometry': row.geometry})
for _, row in metro_lines.iterrows():
    all_lines.append({'name': str(row.get('Name', '')).strip(), 'system': 'Metro', 'geometry': row.geometry})
for _, row in priv_lines.iterrows():
    all_lines.append({'name': str(row.get('line_name', '')).strip(), 'system': 'Private', 'geometry': row.geometry})

def get_connections(line_geom, exclude_name):
    results = []
    for other in all_lines:
        if other['name'] == exclude_name:
            continue
        if line_geom.intersects(other['geometry']):
            results.append((other['system'], other['name']))
        elif line_geom.distance(other['geometry']) < 0.002:
            d = line_geom.distance(other['geometry'])
            results.append((other['system'], f"{other['name']} (NEAR {d*111:.0f}m)"))
    return results

# ============================================================
# PRIVATE CONNECTOR LINES
# ============================================================
print("=" * 80)
print("PRIVATE CONNECTOR LINES (through-service links)")
print("=" * 80)

private_connectors = [
    'Toukai-Imaichi Rail Link',
    'Toukai-Fukukyu Connecting Link',
    'Sanshi Tokuden Connector',
    'Akitetsu Asahi Line Connector',
    'Okaden Chuo Line Connector',
]

for name in private_connectors:
    line = next((l for l in all_lines if l['name'] == name), None)
    if not line:
        print(f"\n  {name}: NOT FOUND")
        continue
    print(f"\n  {name} [{line['system']}]")
    print(f"    Length: {line['geometry'].length * 111:.1f} km")
    conns = get_connections(line['geometry'], name)
    for sys_name, conn_name in conns:
        print(f"    → [{sys_name:>7s}] {conn_name}")

# ============================================================
# OR CONNECTOR + AIRPORT LINES
# ============================================================
print("\n" + "=" * 80)
print("OR CONNECTOR + AIRPORT LINES")
print("=" * 80)

or_connectors = [
    'OR Tokuyama Line Metro Connector',
    'OR Tokuyama Line North Connector',
    'OR Yonezawa - Fukushima Connector',
    'OR Tokuyama Hirao Airport Line',
    'OR Fukushima Airport Line',
    'OR Okami-Tobu Line',
]

for name in or_connectors:
    line = next((l for l in all_lines if l['name'] == name), None)
    if not line:
        print(f"\n  {name}: NOT FOUND")
        continue
    print(f"\n  {name} [{line['system']}]")
    print(f"    Length: {line['geometry'].length * 111:.1f} km")
    conns = get_connections(line['geometry'], name)
    for sys_name, conn_name in conns:
        print(f"    → [{sys_name:>7s}] {conn_name}")

# ============================================================
# COMPARISON SUMMARY
# ============================================================
print("\n" + "=" * 80)
print("COMPARISON: PRIVATE vs OR CONNECTOR LINES")
print("=" * 80)

print("""
PRIVATE CONNECTORS (cross-operator through-service):
  Toukai-Imaichi Rail Link     → Metro Imaichi ↔ Toukai Main
  Toukai-Fukukyu Connecting Link → Toukai Main ↔ Fukukyu Fukushima
  Sanshi Tokuden Connector     → Sanshi Main ↔ Tokuden Sakae (+ OR, Metro)
  Akitetsu Asahi Line Connector → Akitetsu Akita ↔ Metro Asahi (+ Metro H, Tokuden)
  Okaden Chuo Line Connector   → Okaden Toyohama ↔ Metro Chuo

OR CONNECTORS (OR-Metro and OR-OR bridges):
  OR Tokuyama Line Metro Connector → OR Main ↔ Metro Tokuyama
  OR Tokuyama Line North Connector → OR Iwashi ↔ Metro (S, K, Tokuyama) + Sanshi
  OR Yonezawa-Fukushima Connector  → OR Main ↔ OR Fukushima Line

OR AIRPORT BRANCH LINES:
  OR Okami-Tobu Line            → OR Iwashi ↔ Okami Tobu Airport (+ Metro I, N)
  OR Tokuyama Hirao Airport Line → OR Main ↔ Hirao Airport (+ Tokuden Airport Express)
  OR Fukushima Airport Line     → OR Nishi-Harujima ↔ Fukushima Airport (+ Fukuden)
""")
