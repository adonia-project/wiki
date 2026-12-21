import geopandas as gpd
import sys, math
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

r = gpd.read_file(base + r'\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg')
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

# ============================================================
# 1. SYSTEM-LEVEL COMPARISON
# ============================================================
print("=" * 80)
print("OR vs PRIVATE RAILWAY — SYSTEM COMPARISON")
print("=" * 80)

or_data = r[r['system'] == 'OR']
priv_data = r[r['system'] == 'Private']
metro_data = r[r['system'] == 'Metro']

print(f"""
  ┌────────────────────────────────────────────────────────────────┐
  │                    OR          Private      Metro            │
  ├────────────────────────────────────────────────────────────────┤
  │ Stations        {len(or_data):>5}          {len(priv_data):>5}        {len(metro_data):>5}        │
  │ Daily total  {or_data['daily_ridership'].sum():>8,}     {priv_data['daily_ridership'].sum():>8,}   {metro_data['daily_ridership'].sum():>8,}    │
  │ Avg/station    {or_data['daily_ridership'].mean():>6,.0f}         {priv_data['daily_ridership'].mean():>6,.0f}      {metro_data['daily_ridership'].mean():>6,.0f}     │
  │ Hub bonus    {or_data['hub_bonus'].sum():>8,}     {priv_data['hub_bonus'].sum():>8,}   {metro_data['hub_bonus'].sum():>8,}    │
  └────────────────────────────────────────────────────────────────┘
""")

# ============================================================
# 2. HUB HIERARCHY — who owns the biggest stations?
# ============================================================
print("=" * 80)
print("HUB HIERARCHY — Top 20 stations by daily ridership")
print("=" * 80)

top20 = r.nlargest(20, 'daily_ridership')
print(f"\n  {'#':>3s} {'Station':<30s} {'System':>7s} {'Lines':>5s} {'Daily':>9s} {'Hub':>7s} {'Shink':>5s}")
print(f"  {'-'*75}")
for i, (_, s) in enumerate(top20.iterrows(), 1):
    shink = 'YES' if s.get('shinkansen_bonus', 0) > 0 else ''
    print(f"  {i:>3d} {s['name']:<30s} {s['system']:>7s} {s['n_lines']:>5d} {s['daily_ridership']:>9,} {s['hub_bonus']:>7,} {shink:>5s}")

# Count by system
or_top = sum(1 for _, s in top20.iterrows() if s['system'] == 'OR')
priv_top = sum(1 for _, s in top20.iterrows() if s['system'] == 'Private')
metro_top = sum(1 for _, s in top20.iterrows() if s['system'] == 'Metro')
print(f"\n  Top 20 breakdown: OR={or_top}, Private={priv_top}, Metro={metro_top}")

# ============================================================
# 3. WHERE DO THEY COMPETE? Shared hubs (OR + Private at same location)
# ============================================================
print("\n" + "=" * 80)
print("DIRECT COMPETITION — Shared hubs (OR + Private within 0.3 km)")
print("=" * 80)

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return math.sqrt(dx**2 + dy**2)

# Find OR stations that have a Private station nearby
or_stations_list = [(str(row.get('name_en', '')).strip(), row.geometry, row.get('line_name', ''), row.get('shinkansen_interchange', '')) for _, row in or_s.iterrows()]
priv_stations_list = [(str(row.get('name_en', '')).strip(), row.geometry, row.get('line_name', '')) for _, row in priv.iterrows()]

shared_hubs = []
for or_name, or_pt, or_line, or_shink in or_stations_list:
    for priv_name, priv_pt, priv_line in priv_stations_list:
        d = dist_km(or_pt, priv_pt)
        if d < 0.3 and or_name != priv_name:
            # Get ridership for both
            or_r = or_data[or_data['name'] == or_name]
            priv_r = priv_data[priv_data['name'] == priv_name]
            or_daily = or_r['daily_ridership'].max() if len(or_r) > 0 else 0
            priv_daily = priv_r['daily_ridership'].max() if len(priv_r) > 0 else 0
            shared_hubs.append({
                'or_name': or_name, 'or_line': or_line, 'or_daily': or_daily,
                'priv_name': priv_name, 'priv_line': priv_line, 'priv_daily': priv_daily,
                'dist': d
            })

# Deduplicate by OR station name
seen = set()
unique_hubs = []
for h in shared_hubs:
    key = h['or_name']
    if key not in seen:
        seen.add(key)
        unique_hubs.append(h)

unique_hubs.sort(key=lambda x: -(x['or_daily'] + x['priv_daily']))

print(f"\n  {'OR Station':<25s} {'OR Daily':>8s}  {'Private Station':<25s} {'Priv Daily':>8s}  {'Gap':>8s}")
print(f"  {'-'*85}")
for h in unique_hubs[:15]:
    gap = h['or_daily'] - h['priv_daily']
    winner = "OR" if gap > 0 else "Priv"
    print(f"  {h['or_name']:<25s} {h['or_daily']:>8,}  {h['priv_name']:<25s} {h['priv_daily']:>8,}  {gap:>+7,} {winner}")

# ============================================================
# 4. PRIVATE RAILWAY NETWORK — The through-service web
# ============================================================
print("\n" + "=" * 80)
print("PRIVATE RAILWAY NETWORK — Through-service chains")
print("=" * 80)

# Private connector lines
connectors = {
    'Toukai-Imaichi Rail Link': ('Metro Imaichi (I)', 'Toukai Main Line'),
    'Toukai-Fukukyu Connecting Link': ('Toukai Main Line', 'Fukukyu Fukushima Line'),
    'Sanshi Tokuden Connector': ('Sanshi Main Line', 'Tokuden Sakae Line'),
    'Akitetsu Asahi Line Connector': ('Akitetsu Akita Line', 'Metro Asahi (A)'),
    'Okaden Chuo Line Connector': ('Okaden Toyohama Line', 'Metro Chuo (C)'),
}

print(f"\n  Private through-service network:")
print(f"  {'Connector':<35s} {'Links':<45s}")
print(f"  {'-'*80}")
for conn, (a, b) in connectors.items():
    print(f"  {conn:<35s} {a} ↔ {b}")

# ============================================================
# 5. COMPETITIVE CORRIDORS
# ============================================================
print("\n" + "=" * 80)
print("COMPETITIVE CORRIDORS — OR vs Private")
print("=" * 80)

# Group private lines by the OR line they compete with
# Based on the junction analysis from earlier
corridor_competition = {
    'OR Main Line (Chuo → Tokuyama)': {
        'or_daily': or_data[or_data['name'].isin(['Okami Chuo','Minami Okami','Tokuyama','Motomachi','Kairyugawa','Minami Isaniwa','Okami-Tobe'])]['daily_ridership'].sum(),
        'private_lines': [
            ('Toukai Main Line', priv_data[priv_data['name'].isin(['Tamade','Tachikawa','Toukai Tobe'])]['daily_ridership'].sum()),
            ('Tokuden Main Line', priv_data[priv_data['name'].isin(['Tamade','Okami-Tobe','Sumireba'])]['daily_ridership'].sum()),
            ('Tokuden Sakae Line', priv_data[priv_data['name'].isin(['Sakaemachi','Yugawara','Chuo Nagashima','Nagashima Park','Kawabata Mon','Hiyoricho'])]['daily_ridership'].sum()),
        ],
    },
    'OR Iwashi Line (Chuo → coast)': {
        'or_daily': or_data[or_data['name'].isin(['Kamiyacho','Iyo','Imaichi-Meimon'])]['daily_ridership'].sum(),
        'private_lines': [
            ('Sanshi Main Line', priv_data[priv_data['name'].isin(['Tedori Meimon','Iyo','Sanshi Main Line'])]['daily_ridership'].sum()),
            ('Akitetsu Akita Line', priv_data[priv_data['name'].isin(['Kagamimori','Otemachi','Narita'])]['daily_ridership'].sum()),
        ],
    },
    'OR Okazaki Line (city → south)': {
        'or_daily': or_data[or_data['name'].isin(['Okazaki','Shinshiro','Rintani'])]['daily_ridership'].sum(),
        'private_lines': [
            ('Okaden Toyohama Line', priv_data[priv_data['name'].isin(['Toyohama','Tama Center','Isaniwa','Rintani'])]['daily_ridership'].sum()),
            ('Okaden Okazaki Line', priv_data[priv_data['name'].isin(['Okazaki','Mito','Shinshiro'])]['daily_ridership'].sum()),
        ],
    },
}

for corridor, data in corridor_competition.items():
    print(f"\n  {corridor}")
    print(f"    OR daily:   {data['or_daily']:>8,}")
    for line_name, line_daily in data['private_lines']:
        print(f"    {line_name:<25s} {line_daily:>8,}")
    total_priv = sum(d for _, d in data['private_lines'])
    print(f"    {'Private total':<25s} {total_priv:>8,}")
    ratio = total_priv / data['or_daily'] if data['or_daily'] > 0 else 0
    print(f"    Private/OR ratio: {ratio:.2f}x")

# ============================================================
# 6. MARKET SEGMENTATION
# ============================================================
print("\n" + "=" * 80)
print("MARKET SEGMENTATION")
print("=" * 80)

# OR stations by prefecture
print(f"\n  OR ridership by prefecture:")
or_pref = or_data.groupby('prefecture')['daily_ridership'].agg(['sum', 'count']).sort_values('sum', ascending=False)
for pref, row in or_pref.iterrows():
    print(f"    {str(pref):<25s} {row['sum']:>8,} ({int(row['count']):>3d} stations)")

print(f"\n  Private ridership by prefecture:")
priv_pref = priv_data.groupby('prefecture')['daily_ridership'].agg(['sum', 'count']).sort_values('sum', ascending=False)
for pref, row in priv_pref.iterrows():
    print(f"    {str(pref):<25s} {row['sum']:>8,} ({int(row['count']):>3d} stations)")

# ============================================================
# 7. THE RIVALRY SUMMARY
# ============================================================
print("\n" + "=" * 80)
print("THE RIVALRY — Summary")
print("=" * 80)

print(f"""
  OR (Okami Railways)            Private Railways (22 companies)
  ─────────────────────          ──────────────────────────────────
  316 stations, 19 lines        404 stations, 22 lines
  12.1M daily ridership           7.5M daily ridership
  38K avg/station                 19K avg/station
  Single operator                 22 operators + through-service
  130 km/h Main Line              100-110 km/h main lines
  Shinkansen (7 stations)        No shinkansen
  Serves all 48 prefectures      Serves Okami + 6 prefectures

  OR STRATEGY:
  • Intercity backbone — Main Line is the spine of the region
  • Speed — 130 km/h, shinkansen at major hubs
  • Convenience — stops at every city hub, still faster
  • Airport express: single-operator, 49 min Tobu→Hirao

  PRIVATE STRATEGY:
  • Through-service web — connector links chain operators together
  • Coverage — serves Tama ward, city center, corridors OR doesn't
  • Local density — 404 stations vs OR's 316, more local stops
  • Airport express: 3-operator through-service, 67 min Tobu→Hirao

  THE COMPETITION:
  • OR owns the top 20 stations (14 of 20 are OR)
  • Private's biggest hub (Otemachi, 57K) < OR's 5th biggest
  • But private serves different catchment — Tama ward has zero OR stations
  • Private can't beat OR on speed or hub size
  • Private competes on COVERAGE — being where OR isn't

  REAL-WORLD PARALLEL:
  • OR = JR East — intercity backbone, shinkansen, major hubs
  • Private = Tokyu/Keio/Odakyu — commuter corridors, through-service
  • Connector links = through-service tracks (直通運転)
  • Airport express = JR Narita Express vs Keisei Skyliner
""")
