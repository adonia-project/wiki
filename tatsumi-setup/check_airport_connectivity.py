import json, sys, math
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Check airport stations and their neighbors
def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return R * 2 * math.asin(math.sqrt(a))

# Collect all stations
all_stations = []
for line_code, stations in data['metro'].items():
    for s in stations:
        s['system'] = 'Metro'
        s['line_code'] = line_code
        s['line_name'] = f"Metro {line_code}"
        all_stations.append(s)
for line_name, line_data in data['or'].items():
    for s in line_data['stations']:
        s['system'] = 'OR'
        s['line_code'] = line_data.get('code', '')
        s['line_name'] = line_name
        all_stations.append(s)
for line_name, line_data in data['private'].items():
    for s in line_data['stations']:
        s['system'] = 'Private'
        s['line_code'] = line_data.get('code', '')
        s['line_name'] = line_name
        all_stations.append(s)

# Find airport stations
airports = ['Okami-Tobu Airport', 'Fukushima Airport', 'Tokuyama Hirao Airport']

for airport_name in airports:
    print(f"\n{'='*60}")
    print(f"  {airport_name}")
    print(f"{'='*60}")

    airport_stations = [s for s in all_stations if airport_name.lower() in s.get('name_en', '').lower()]
    for s in airport_stations:
        print(f"\n  Station: {s['name_en']} ({s.get('name_jp', '')})")
        print(f"  Line: {s['system']} {s['line_code']} {s['line_name']}")
        print(f"  Coords: {s['lat']:.6f}, {s['lon']:.6f}")
        print(f"  Sequence: {s['sequence']}")

        # Find nearby stations within 1km
        nearby = []
        for other in all_stations:
            if other is s:
                continue
            if other['line_name'] == s['line_name']:
                continue
            dist = haversine(s['lat'], s['lon'], other['lat'], other['lon'])
            if dist < 1.0:
                nearby.append((dist, other))

        nearby.sort(key=lambda x: x[0])
        if nearby:
            print(f"  Nearby stations (within 1km, different lines):")
            for dist, other in nearby[:10]:
                print(f"    {dist:.3f} km — {other['name_en']} ({other.get('name_jp', '')}) — {other['system']} {other['line_code']} {other['line_name']}")
        else:
            print(f"  NO nearby stations on other lines within 1km!")

        # Also check what's the next/prev station on the same line
        same_line = [st for st in all_stations if st['line_name'] == s['line_name']]
        same_line.sort(key=lambda x: x['sequence'])
        idx = next((i for i, st in enumerate(same_line) if st['sequence'] == s['sequence']), None)
        if idx is not None:
            if idx > 0:
                prev = same_line[idx-1]
                dist = haversine(s['lat'], s['lon'], prev['lat'], prev['lon'])
                print(f"  Previous on line: {prev['name_en']} ({dist:.1f} km away)")
            if idx < len(same_line) - 1:
                nxt = same_line[idx+1]
                dist = haversine(s['lat'], s['lon'], nxt['lat'], nxt['lon'])
                print(f"  Next on line: {nxt['name_en']} ({dist:.1f} km away)")

# Also check: what lines are near each airport?
print("\n\n" + "="*60)
print("  CONNECTIVITY CHECK")
print("="*60)

# Check OR Fukushima Airport Line
print("\nOR Fukushima Airport Line:")
fa_line = data['or'].get('OR Fukushima Airport Line', {})
for s in fa_line.get('stations', []):
    print(f"  {s['name_en']} — seq {s.get('sequence')} — {s['lat']:.4f}, {s['lon']:.4f}")
    # Find nearby
    for other in all_stations:
        if other['line_name'] == 'OR Fukushima Airport Line':
            continue
        dist = haversine(s['lat'], s['lon'], other['lat'], other['lon'])
        if dist < 0.5:
            print(f"    → {dist:.2f} km: {other['name_en']} — {other['system']} {other['line_code']} {other['line_name']}")

# Check Fukuden Fukushima Airport Line
print("\nFukuden Fukushima Airport Line:")
fukuden = data['private'].get('Fukuden Fukushima Airport Line', {})
for s in fukuden.get('stations', []):
    print(f"  {s['name_en']} — seq {s.get('sequence')} — {s.get('lat', 'N/A')}, {s.get('lon', 'N/A')}")
    if s.get('lat'):
        for other in all_stations:
            if other['line_name'] == 'Fukuden Fukushima Airport Line':
                continue
            dist = haversine(s['lat'], s['lon'], other['lat'], other['lon'])
            if dist < 0.5:
                print(f"    → {dist:.2f} km: {other['name_en']} — {other['system']} {other['line_code']} {other['line_name']}")

# Check OR Tokuyama Hirao Airport Line
print("\nOR Tokuyama Hirao Airport Line:")
ta_line = data['or'].get('OR Tokuyama Hirao Airport Line', {})
for s in ta_line.get('stations', []):
    print(f"  {s['name_en']} — seq {s.get('sequence')} — {s['lat']:.4f}, {s['lon']:.4f}")
    for other in all_stations:
        if other['line_name'] == 'OR Tokuyama Hirao Airport Line':
            continue
        dist = haversine(s['lat'], s['lon'], other['lat'], other['lon'])
        if dist < 0.5:
            print(f"    → {dist:.2f} km: {other['name_en']} — {other['system']} {other['line_code']} {other['line_name']}")

# Check Tokuden Airport Express
print("\nTokuden Airport Express Line (first and last 3 stations):")
tx = data['private'].get('Tokuden Airport Express Line', {})
tx_stations = tx.get('stations', [])
for s in tx_stations[:3] + tx_stations[-3:]:
    print(f"  {s['name_en']} — seq {s.get('sequence')} — {s.get('lat', 'N/A')}, {s.get('lon', 'N/A')}")
    if s.get('lat'):
        for other in all_stations:
            if other['line_name'] == 'Tokuden Airport Express Line':
                continue
            dist = haversine(s['lat'], s['lon'], other['lat'], other['lon'])
            if dist < 0.5:
                print(f"    → {dist:.2f} km: {other['name_en']} — {other['system']} {other['line_code']} {other['line_name']}")

# Check OR Okami-Tobu Line
print("\nOR Okami-Tobu Line:")
z_line = data['or'].get('OR Okami-Tobu Line', {})
for s in z_line.get('stations', []):
    print(f"  {s['name_en']} — seq {s.get('sequence')} — {s['lat']:.4f}, {s['lon']:.4f}")
    for other in all_stations:
        if other['line_name'] == 'OR Okami-Tobu Line':
            continue
        dist = haversine(s['lat'], s['lon'], other['lat'], other['lon'])
        if dist < 0.5:
            print(f"    → {dist:.2f} km: {other['name_en']} — {other['system']} {other['line_code']} {other['line_name']}")

# Check Metro Imaichi Line (I) — first 3 stations
print("\nMetro Imaichi Line (I) — first 3 stations:")
i_line = data['metro'].get('I', [])
for s in i_line[:3]:
    print(f"  {s['name_en']} — seq {s['sequence']} — {s['lat']:.4f}, {s['lon']:.4f}")
    for other in all_stations:
        if other.get('line_code') == 'I' and other.get('system') == 'Metro':
            continue
        dist = haversine(s['lat'], s['lon'], other['lat'], other['lon'])
        if dist < 0.5:
            print(f"    → {dist:.2f} km: {other['name_en']} — {other['system']} {other['line_code']} {other['line_name']}")
