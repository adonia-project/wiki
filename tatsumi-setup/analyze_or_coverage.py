import sys, math
sys.stdout.reconfigure(encoding='utf-8')
import geopandas as gpd

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
wards = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg')

# ============================================================
# 1. WARD COVERAGE — which systems serve which wards
# ============================================================

print("=" * 80)
print("WARD COVERAGE — Which systems serve which wards")
print("=" * 80)

# OR stations in Okami by ward (using municipality)
or_okami = or_s[or_s['municipality'] == 'Okami']
print(f"\n  OR stations in Okami: {len(or_okami)}")
print(f"  OR lines in Okami:")
for line in sorted(or_okami['line_name'].unique()):
    sub = or_okami[or_okami['line_name'] == line]
    print(f"    {line}: {len(sub)} stations")

# Private stations by ward
print(f"\n  Private stations by ward:")
priv_ward_counts = {}
for ward in sorted([str(w) if w else 'None' for w in priv['ward'].dropna().unique()]):
    count = len(priv[priv['ward'] == ward])
    # Get lines serving this ward
    ward_stations = priv[priv['ward'] == ward]
    lines = sorted(ward_stations['line_name'].dropna().unique())
    priv_ward_counts[ward] = count
    print(f"    {ward:<15s}: {count:>3d} stations  ({', '.join(lines)})")

# Metro stations by ward
print(f"\n  Metro stations by ward:")
metro_ward_counts = {}
for ward in sorted([str(w) if w else 'None' for w in metro['ward'].dropna().unique()]):
    count = len(metro[metro['ward'] == ward])
    metro_ward_counts[ward] = count
    if count >= 5:
        print(f"    {ward:<15s}: {count:>3d} stations")

# ============================================================
# 2. WARD COVERAGE MATRIX
# ============================================================
print(f"\n{'='*80}")
print("WARD COVERAGE MATRIX")
print("=" * 80)

all_wards = sorted([str(w) if w else 'None' for w in wards['ward'].dropna().unique()])

# Count OR stations per ward (using spatial join or municipality)
# OR uses municipality field, not ward. Let me check which wards OR stations fall into
# by doing a spatial join
or_in_wards = gpd.sjoin(or_okami, wards[['ward', 'geometry']].to_crs(or_okami.crs), how='left', predicate='within')
or_ward_counts = {}
for _, row in or_in_wards.iterrows():
    w = str(row.get('ward_right', row.get('ward', ''))).strip()
    if w and w != 'None' and w != 'nan':
        or_ward_counts[w] = or_ward_counts.get(w, 0) + 1

print(f"\n  {'Ward':<15s} {'OR':>5s} {'Metro':>6s} {'Private':>8s}  {'OR lines':>30s}  {'Private lines':>40s}")
print(f"  {'-'*110}")

for ward in all_wards:
    or_count = or_ward_counts.get(ward, 0)
    metro_count = metro_ward_counts.get(ward, 0)
    priv_count = priv_ward_counts.get(ward, 0)
    
    # Which OR lines serve this ward
    or_lines_here = set()
    if or_count > 0:
        ward_geom = wards[wards['ward'] == ward].iloc[0].geometry
        for _, s in or_okami.iterrows():
            if s.geometry.within(ward_geom):
                or_lines_here.add(str(s.get('line_name', '')).strip())
    
    # Which private lines serve this ward
    priv_lines_here = set()
    if priv_count > 0:
        ward_priv = priv[priv['ward'] == ward]
        priv_lines_here = set(str(l).strip() for l in ward_priv['line_name'].dropna().unique())
    
    if or_count > 0 or metro_count >= 5 or priv_count > 0:
        or_str = ', '.join(sorted(or_lines_here)) if or_lines_here else '—'
        priv_str = ', '.join(sorted(priv_lines_here)) if priv_lines_here else '—'
        print(f"  {ward:<15s} {or_count:>5d} {metro_count:>6d} {priv_count:>8d}  {or_str:>30s}  {priv_str:>40s}")

# ============================================================
# 3. WARDS WITH NO OR SERVICE
# ============================================================
print(f"\n{'='*80}")
print("WARDS WITH NO OR SERVICE")
print("=" * 80)

no_or = []
for ward in all_wards:
    or_count = or_ward_counts.get(ward, 0)
    metro_count = metro_ward_counts.get(ward, 0)
    priv_count = priv_ward_counts.get(ward, 0)
    if or_count == 0:
        # Get ward population
        ward_data = wards[wards['ward'] == ward]
        pop = int(ward_data.iloc[0]['population']) if len(ward_data) > 0 else 0
        area = ward_data.iloc[0]['area_km2'] if len(ward_data) > 0 else 0
        density = int(ward_data.iloc[0]['density_per_km2']) if len(ward_data) > 0 else 0
        no_or.append((ward, metro_count, priv_count, pop, area, density))
        print(f"  {ward:<15s}  Metro={metro_count:>3d}  Private={priv_count:>3d}  Pop={pop:>8,}  Area={area:>5.1f}km²  Density={density:>5,}/km²")

if no_or:
    total_pop = sum(p for _, _, _, p, _, _ in no_or)
    print(f"\n  Total population in wards with no OR: {total_pop:,}")

# ============================================================
# 4. WARD POPULATION + DENSITY
# ============================================================
print(f"\n{'='*80}")
print("WARD POPULATION & DENSITY")
print("=" * 80)

print(f"\n  {'Ward':<15s} {'Pop':>10s} {'Area':>7s} {'Density':>10s} {'OR':>4s} {'Metro':>6s} {'Priv':>5s}")
print(f"  {'-'*65}")

for _, w in wards.sort_values('population', ascending=False).iterrows():
    ward = str(w['ward']).strip()
    pop = int(w['population'])
    area = w['area_km2']
    density = int(w['density_per_km2'])
    or_count = or_ward_counts.get(ward, 0)
    metro_count = metro_ward_counts.get(ward, 0)
    priv_count = priv_ward_counts.get(ward, 0)
    print(f"  {ward:<15s} {pop:>10,} {area:>6.1f}km² {density:>9,}/km² {or_count:>4d} {metro_count:>6d} {priv_count:>5d}")

# ============================================================
# 5. OR LINE ROLES — what each OR line does in the city
# ============================================================
print(f"\n{'='*80}")
print("OR LINE ROLES IN OKAMI CITY")
print("=" * 80)

for line in sorted(or_okami['line_name'].unique()):
    sub = or_okami[or_okami['line_name'] == line].sort_values('sequence')
    print(f"\n  {line} ({len(sub)} stations in Okami):")
    for _, s in sub.iterrows():
        name = str(s.get('name_en', '')).strip()
        hub = 'HUB' if s.get('is_hub', False) else ''
        shink = 'SHINK' if s.get('shinkansen_interchange', '') else ''
        metro_int = str(s.get('metro_interchange', ''))[:50] if s.get('metro_interchange') else ''
        print(f"    {name:<25s} {hub:>4s} {shink:>5s}  Metro: {metro_int}")

# ============================================================
# 6. HISTORICAL ANALYSIS
# ============================================================
print(f"\n{'='*80}")
print("HISTORICAL ANALYSIS — Why OR has only 44 city stations")
print("=" * 80)

print(f"""
  OBSERVATIONS:
  1. OR has 44 stations in Okami city across 7 lines
  2. Private railways have 80+ stations across 14 wards
  3. Metro has 412 stations across 37+ areas
  4. Many wards have ZERO OR stations — including Tama (densest ward)

  OR LINE ROLES:
  • OR Main Line (13 stations): Through-route to other cities.
    Only stops at major hubs — Chuo, Minami Okami, Tobeguchi, etc.
    Designed for intercity travel, not local commuting.
  • OR Okami Loop Line (16 stations): Circle line around the core.
    Like Tokyo's Yamanote Line — 29 stations for all of Tokyo.
    16 stations for Okami is proportional.
  • OR Iwashi Line (4 stations): Branch to the coast.
    Only 4 stations within city limits — the rest is intercity.
  • OR Minato Line (5 stations): Port area branch.
  • OR Okazaki Line (3 stations): Branch to Okazaki.
    Only 3 stations within city — the rest is intercity.
  • OR Fukushima Line (2 stations): Branch to Fukushima.
    Only 2 stations within city — the rest is intercity.

  PATTERN:
  OR was built as an INTERCITY railway. Its city stations are
  almost all on the Loop Line (16) and the Main Line (13).
  The branch lines (Iwashi, Minato, Okazaki, Fukushima) have
  only 2-5 stations within the city — they exit the city quickly
  and become intercity lines.

  This is exactly like JR in real Japanese cities:
  • JR Yamanote Line: 29 stations in Tokyo (circle line)
  • JR Chuo Rapid: ~15 stations in central Tokyo
  • JR Keihin-Tohoku: ~15 stations in central Tokyo
  • Total JR stations in Tokyo's 23 wards: ~50-60
  • Tokyo Metro: 180+ stations
  • Private railways: hundreds more

  OR's 44 stations in Okami is CONSISTENT with a JR-type operator.
  The private railways were likely built FIRST as local lines
  serving specific corridors (Tama, Nagata, Uonuma, Hineno).
  OR came later as the national intercity backbone, with only
  a loop line and through-routes through the city.

  HISTORICAL NARRATIVE:
  1. Private railways built first (late 1800s/early 1900s)
     — Local lines serving specific wards and corridors
     — Otemachi developed as the private railway hub
  2. OR Main Line built later as intercity backbone
     — Connected Okami to Akita, Yonezawa, Tokuyama, Fukushima
     — Only stopped at major city hubs (Chuo, Minami Okami)
  3. OR Loop Line built to circle the core
     — Like Yamanote Line — limited stations, express-oriented
  4. Metro built last to fill the gaps
     — Dense network serving every ward
     — Through-service with private railways via connector links
  5. OR never expanded its city network
     — Private railways already owned the local market
     — OR focused on intercity and shinkansen instead
     — Tama ward (densest) has zero OR stations — private only
""")
