import geopandas as gpd
import sys
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

or_s = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg', layer='Private Railways Stations')

# Find all airport stations
print("=== AIRPORT STATIONS (all systems) ===\n")

for label, df, name_col, line_col in [
    ('OR', or_s, 'name_en', 'line_name'),
    ('Metro', metro, 'name_en', 'line_code'),
    ('Private', priv, 'name_en', 'line_name'),
]:
    for _, row in df.iterrows():
        name = str(row.get(name_col, '')).strip()
        if 'airport' in name.lower() or 'kuko' in name.lower() or 'hirao' in name.lower() or 'tobu' in name.lower() and 'airport' in name.lower():
            line = str(row.get(line_col, '')).strip()
            pref = str(row.get('prefecture', '')).strip() if 'prefecture' in df.columns else ''
            print(f"  [{label:>7s}] {name:<40s} line={line:<25s} pref={pref}")

# More thorough search
print("\n=== ALL STATIONS WITH 'AIRPORT' OR 'HIRAO' IN NAME ===\n")
for label, df, name_col in [
    ('OR', or_s, 'name_en'),
    ('Metro', metro, 'name_en'),
    ('Private', priv, 'name_en'),
]:
    for _, row in df.iterrows():
        name = str(row.get(name_col, '')).strip()
        if 'airport' in name.lower() or 'hirao' in name.lower() or 'fukushima' in name.lower() and 'airport' in name.lower():
            line = str(row.get('line_name' if label != 'Metro' else 'line_code', '')).strip()
            print(f"  [{label:>7s}] {name:<45s} line={line}")

# Check OR line codes for airport/connector lines
print("\n=== OR AIRPORT/CONNECTOR LINES ===\n")
or_lines = or_s['line_name'].unique()
for l in or_lines:
    l_str = str(l) if l else ''
    if 'airport' in l_str.lower() or 'connector' in l_str.lower() or 'hirao' in l_str.lower():
        stations = or_s[or_s['line_name'] == l].sort_values('sequence')
        print(f"  Line: {l} ({len(stations)} stations)")
        for _, s in stations.iterrows():
            seq = s['sequence']
            seq_str = f"{int(seq):>3d}" if seq == seq else "  ?"
            print(f"    {seq_str}. {s['name_en']:<35s} pref={s.get('prefecture','')}")
        print()

# Check Private lines for airport
print("\n=== PRIVATE AIRPORT LINES ===\n")
priv_lines = priv['line_name'].unique()
for l in priv_lines:
    if 'airport' in l.lower() or 'hirao' in l.lower():
        stations = priv[priv['line_name'] == l].sort_values('sequence')
        print(f"  Line: {l} ({len(stations)} stations)")
        for _, s in stations.iterrows():
            seq = s['sequence']
            seq_str = f"{int(seq):>3d}" if seq == seq else "  ?"
            print(f"    {seq_str}. {s['name_en']:<35s}")
        print()

# Check for airport express lines
print("\n=== PRIVATE LINES WITH 'EXPRESS' OR 'AIRPORT' ===\n")
for l in priv_lines:
    l_str = str(l) if l else ''
    if 'express' in l_str.lower() or 'airport' in l_str.lower():
        stations = priv[priv['line_name'] == l].sort_values('sequence')
        print(f"  Line: {l} ({len(stations)} stations)")
        for _, s in stations.iterrows():
            seq = s['sequence']
            seq_str = f"{int(seq):>3d}" if seq == seq else "  ?"
            print(f"    {seq_str}. {s['name_en']:<35s}")
        print()
