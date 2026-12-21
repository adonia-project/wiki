import geopandas as gpd
from shapely.geometry import Point
import sys, re, random
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\OR Railways\OR Stations v5b.gpkg'
stations = gpd.read_file(path, layer='OR Stations')

def dist_km(pt1, pt2):
    dx = (pt1.x - pt2.x) * 106.5
    dy = (pt1.y - pt2.y) * 111.0
    return (dx**2 + dy**2) ** 0.5

# Find all stations that share a name across different lines
# Group by name_en
from collections import defaultdict
name_to_stations = defaultdict(list)
for idx, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    line = str(row.get('line_name', '')).strip()
    seq = int(row.get('sequence', 0))
    is_hub = bool(row.get('is_hub', False))
    pt = row.geometry
    name_to_stations[name].append({
        'idx': idx, 'line': line, 'seq': seq, 'is_hub': is_hub,
        'pt': pt, 'lon': pt.x, 'lat': pt.y,
    })

# Find names that appear on multiple lines
print("=== CROSS-LINE NAME DUPLICATES ===\n")
print(f"{'Name':28s} {'Line':40s} {'Seq':>3s} {'Hub':>4s}  {'Lon':>8s} {'Lat':>8s}  {'Same pos?'}")
print("-" * 160)

problems = []
for name in sorted(name_to_stations.keys()):
    entries = name_to_stations[name]
    if len(entries) < 2:
        continue
    
    # Check if they're on different lines
    lines = set(e['line'] for e in entries)
    if len(lines) < 2:
        continue  # Same line, different stations — checked separately
    
    # Check if they're at the same position (convergence) or different
    positions = [(e['lon'], e['lat']) for e in entries]
    all_same = True
    for i in range(len(positions)):
        for j in range(i+1, len(positions)):
            d = dist_km(Point(positions[i]), Point(positions[j]))
            if d > 0.5:  # More than 500m apart
                all_same = False
    
    if all_same:
        # Same position — convergence hub, correct
        status = "SAME POS (convergence OK)"
    else:
        # Different positions — one is the real station, others are impostors
        status = "*** DIFFERENT POSITIONS ***"
        problems.append((name, entries))
    
    for e in entries:
        print(f"  {name:28s} {e['line']:40s} {e['seq']:3d} {'HUB' if e['is_hub'] else '':>4s}  {e['lon']:8.4f} {e['lat']:8.4f}  {status}")

print(f"\n=== SUMMARY ===")
print(f"  Cross-line name duplicates: {len([n for n in name_to_stations if len(set(e['line'] for e in name_to_stations[n])) >= 2])}")
print(f"  Same position (OK): {len([n for n in name_to_stations if len(set(e['line'] for e in name_to_stations[n])) >= 2]) - len(problems)}")
print(f"  Different positions (PROBLEM): {len(problems)}")

if problems:
    print(f"\n=== PROBLEM NAMES (same name, different positions) ===\n")
    for name, entries in problems:
        print(f"\n  '{name}' appears on {len(entries)} lines at different positions:")
        for e in entries:
            d = e.get('dist', 0)
            print(f"    {e['line']:40s} s{e['seq']:02d}  hub={e['is_hub']}  ({e['lon']:.4f}, {e['lat']:.4f})")
        
        # Determine which one should keep the name:
        # Priority: hub station at convergence > hub station > station closest to town center
        hub_entries = [e for e in entries if e['is_hub']]
        if hub_entries:
            # Among hubs, prefer the one where multiple lines converge
            # The one with the most unique lines at the same position
            best = hub_entries[0]
            print(f"    -> KEEP: {best['line']} s{best['seq']:02d} (hub at convergence)")
            print(f"    -> RENAME: others")
        else:
            # No hubs — pick the one closest to other stations with same base name
            print(f"    -> No hubs, need manual decision")
