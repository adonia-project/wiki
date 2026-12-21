import geopandas as gpd
import sys
import statistics
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Japanese metro train lengths (20m cars):
# 4-car:  80m  -> min spacing ~250m (170m between platforms)
# 5-car:  100m -> min spacing ~300m (200m between platforms)
# 6-car:  120m -> min spacing ~350m (230m between platforms)
# 8-car:  160m -> min spacing ~450m (290m between platforms)
# 10-car: 200m -> min spacing ~550m (350m between platforms)
# People mover (AGT): ~45m -> min spacing ~200m

def max_train_for_spacing(min_spacing):
    """Determine max train length based on minimum station spacing"""
    if min_spacing < 200:
        return "people mover (AGT)"
    elif min_spacing < 250:
        return "4-car (80m)"
    elif min_spacing < 300:
        return "5-car (100m)"
    elif min_spacing < 350:
        return "6-car (120m)"
    elif min_spacing < 450:
        return "8-car (160m)"
    else:
        return "10-car (200m)"

# Get all lines
line_codes = sorted([lc for lc in stations['line_code'].astype(str).str.strip().unique() if lc and lc not in ('None', 'nan')])

print("=" * 80)
print("OKAMI METRO — FULL SYSTEM ANALYSIS")
print("=" * 80)

line_data = []

for lc in line_codes:
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    if len(line_st) < 2:
        continue
    
    # Calculate all spacings
    spacings = []
    coords_list = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in line_st.iterrows()]
    for i in range(len(coords_list)-1):
        dx = coords_list[i+1][0] - coords_list[i][0]
        dy = coords_list[i+1][1] - coords_list[i][1]
        dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
        spacings.append((coords_list[i][2], coords_list[i+1][2], coords_list[i][3], coords_list[i+1][3], dist_m))
    
    min_sp = min(s[4] for s in spacings)
    max_sp = max(s[4] for s in spacings)
    avg_sp = statistics.mean(s[4] for s in spacings)
    median_sp = statistics.median(s[4] for s in spacings)
    
    # Find tight gaps
    tight_gaps = [s for s in spacings if s[4] < 500]
    wide_gaps = [s for s in spacings if s[4] > 4000]
    
    # Determine train capacity
    train_type = max_train_for_spacing(min_sp)
    
    # Get termini
    first = line_st.iloc[0]
    last = line_st.iloc[-1]
    
    # Count hubs
    hub_count = sum(1 for _, row in line_st.iterrows() if f'({lc})' in str(row.get('name_en', '')).strip())
    
    line_data.append({
        'code': lc,
        'count': len(line_st),
        'min': min_sp,
        'max': max_sp,
        'avg': avg_sp,
        'median': median_sp,
        'train': train_type,
        'first': str(first.get('name_en', '')).strip(),
        'last': str(last.get('name_en', '')).strip(),
        'hubs': hub_count,
        'tight_gaps': tight_gaps,
        'wide_gaps': wide_gaps,
        'spacings': spacings
    })

# Print summary table
print(f"\n{'Line':<5} {'Stations':>8} {'Min':>8} {'Max':>8} {'Avg':>8} {'Med':>8} {'Hubs':>5}  {'Train Type':<20}  Termini")
print("-" * 120)
for d in line_data:
    print(f"{d['code']:<5} {d['count']:>8} {d['min']:>7.0f}m {d['max']:>7.0f}m {d['avg']:>7.0f}m {d['median']:>7.0f}m {d['hubs']:>5}  {d['train']:<20}  {d['first'][:20]} -> {d['last'][:20]}")

# Print tight gaps per line
print(f"\n{'=' * 80}")
print("TIGHT GAPS (<500m)")
print(f"{'=' * 80}")
for d in line_data:
    if d['tight_gaps']:
        print(f"\n  Line {d['code']} ({d['train']}):")
        for name1, name2, sid1, sid2, dist in d['tight_gaps']:
            gap = dist - 200  # approximate platform gap for 10-car
            print(f"    {sid1} {name1} -> {sid2} {name2}: {dist:.0f}m")

# Print wide gaps per line
print(f"\n{'=' * 80}")
print("WIDE GAPS (>4000m)")
print(f"{'=' * 80}")
for d in line_data:
    if d['wide_gaps']:
        print(f"\n  Line {d['code']}:")
        for name1, name2, sid1, sid2, dist in d['wide_gaps']:
            print(f"    {sid1} {name1} -> {sid2} {name2}: {dist:.0f}m")

# Through-running analysis
print(f"\n{'=' * 80}")
print("THROUGH-RUNNING ANALYSIS")
print(f"{'=' * 80}")
print("""
Requirements for through-running (直通運転):
- 10-car or 8-car capacity (high demand corridor)
- Consistent spacing (suburban-style at termini)
- Clear extension direction (terminus at city boundary)
- Multiple hub connections (interchange potential)

Candidates:""")

# Find lines with 10-car or 8-car capacity
for d in line_data:
    if '10-car' in d['train'] or '8-car' in d['train']:
        # Check if termini are at suburban edges (avg spacing > 2000m at ends)
        first_5 = [s[4] for s in d['spacings'][:3]]
        last_5 = [s[4] for s in d['spacings'][-3:]]
        avg_end = statistics.mean(first_5 + last_5) if (first_5 + last_5) else 0
        
        print(f"\n  Line {d['code']}: {d['first']} -> {d['last']}")
        print(f"    Capacity: {d['train']}")
        print(f"    Stations: {d['count']}, Hubs: {d['hubs']}")
        print(f"    Avg spacing at ends: {avg_end:.0f}m")
        print(f"    Spacing profile: min={d['min']:.0f}m, avg={d['avg']:.0f}m, max={d['max']:.0f}m")
        
        # Check end spacing
        if avg_end > 2000:
            print(f"    -> Terminal spacing is SUBURBAN — good for through-running")
        else:
            print(f"    -> Terminal spacing is URBAN — less ideal for through-running")

# People mover / light lines
print(f"\n  Light capacity lines (4-6 car, people mover):")
for d in line_data:
    if '4-car' in d['train'] or '5-car' in d['train'] or '6-car' in d['train'] or 'people mover' in d['train']:
        print(f"    Line {d['code']}: {d['train']} — {d['count']} stations, {d['first']} -> {d['last']}")

print(f"\n{'=' * 80}")
print("TOTAL SYSTEM")
print(f"{'=' * 80}")
total_stations = sum(d['count'] for d in line_data)
print(f"  Total stations: {total_stations}")
print(f"  Total lines: {len(line_data)}")
print(f"  Total hubs: {sum(d['hubs'] for d in line_data)}")
