import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# Load ridership data (has hub info)
r = gpd.read_file(base + r'\Non OR Railways of Okaiken\OKAMI_STATION_RIDERSHIP.gpkg')

# Load OR station data (has hub flags, dist_from_chuo)
or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

# ============================================================
# OR ROUTE: Identify major hubs on the route
# Tobu Airport → Iwashi → OR Main → Hirao Airport (diverges before Tokuyama)
# ============================================================

# OR Main Line stations from Chuo to ~52 km (where Hirao branch diverges)
or_main = or_s[or_s['line_name'] == 'OR Main Line'].sort_values('sequence')
or_main_segment = or_main[or_main['dist_from_chuo_km'] <= 53].copy()

# Iwashi Line stations from Kamiyacho area (where Tobu branch connects) to Main Line junction
or_iwashi = or_s[or_s['line_name'] == 'OR Iwashi Line'].sort_values('sequence')
# Only the first few stations near the Tobu junction (dist_chuo 0-10)
or_iwashi_segment = or_iwashi[or_iwashi['dist_from_chuo_km'] <= 10].copy()

# Tobu branch
or_tobu = or_s[or_s['line_name'] == 'OR Okami-Tobu Line'].sort_values('sequence')

print("=" * 80)
print("OR ROUTE — HUB ANALYSIS")
print("=" * 80)
print(f"\n  OR Okami-Tobu Line stations:")
for _, s in or_tobu.iterrows():
    print(f"    {s['name_en']:<30s} dist_chuo={s['dist_from_chuo_km']:>5.1f}km  hub={s.get('is_hub', False)}")

print(f"\n  OR Iwashi Line (near city, dist_chuo ≤ 10km):")
for _, s in or_iwashi_segment.iterrows():
    print(f"    {s['name_en']:<30s} dist_chuo={s['dist_from_chuo_km']:>5.1f}km  hub={s.get('is_hub', False)}")

print(f"\n  OR Main Line (Chuo → 53km, before Hirao branch):")
for _, s in or_main_segment.iterrows():
    hub = s.get('is_hub', False)
    shink = 'SHINK' if s.get('shinkansen_interchange', '') else ''
    print(f"    {s['name_en']:<30s} dist_chuo={s['dist_from_chuo_km']:>5.1f}km  hub={hub}  {shink}")

# Get ridership for these stations from the ridership GeoPackage
print(f"\n  Ridership for OR route hubs:")
for _, s in or_main_segment.iterrows():
    name = str(s['name_en']).strip()
    r_match = r[(r['name'] == name) & (r['system'] == 'OR')]
    if len(r_match) > 0:
        for _, rm in r_match.iterrows():
            print(f"    {name:<30s} lines={rm['n_lines']}  daily={rm['daily_ridership']:>7,}  hub_bonus={rm['hub_bonus']:>6,}")

# ============================================================
# PRIVATE ROUTE: Identify major hubs on the Metro Imaichi line
# ============================================================

print("\n" + "=" * 80)
print("PRIVATE ROUTE — HUB ANALYSIS")
print("=" * 80)

imaichi = metro[metro['line_code'] == 'I'].sort_values('sequence')
print(f"\n  Metro Imaichi Line (I) — all stations:")
for _, s in imaichi.iterrows():
    name = str(s.get('name_en', '')).strip()
    # Find in ridership data
    r_match = r[(r['name'] == name) & (r['system'] == 'Metro')]
    if len(r_match) > 0:
        rm = r_match.iloc[0]
        print(f"    {name:<35s} lines={rm['n_lines']}  daily={rm['daily_ridership']:>7,}  hub_bonus={rm['hub_bonus']:>6,}")
    else:
        print(f"    {name:<35s} (no ridership data)")

# Toukai Main Line
print(f"\n  Toukai Main Line — major stations:")
toukai = priv[priv['line_name'] == 'Toukai Main Line'].sort_values('sequence')
for _, s in toukai.iterrows():
    name = str(s.get('name_en', '')).strip()
    r_match = r[(r['name'] == name) & (r['system'] == 'Private')]
    if len(r_match) > 0:
        rm = r_match.iloc[0]
        if rm['n_lines'] >= 2 or rm['daily_ridership'] > 30000:
            print(f"    {name:<35s} lines={rm['n_lines']}  daily={rm['daily_ridership']:>7,}  hub_bonus={rm['hub_bonus']:>6,}")

# Tokuden Airport Express
print(f"\n  Tokuden Airport Express — all stations:")
tokuden = priv[priv['line_name'] == 'Tokuden Airport Express Line'].sort_values('sequence')
for _, s in tokuden.iterrows():
    name = str(s.get('name_en', '')).strip()
    r_match = r[(r['name'] == name) & (r['system'] == 'Private')]
    if len(r_match) > 0:
        rm = r_match.iloc[0]
        print(f"    {name:<35s} lines={rm['n_lines']}  daily={rm['daily_ridership']:>7,}  hub_bonus={rm['hub_bonus']:>6,}")
    else:
        print(f"    {name:<35s} (no ridership data)")
