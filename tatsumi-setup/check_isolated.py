import json, sys, math
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    return R * 2 * math.asin(math.sqrt(a))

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

# Check TX line — all stations and their nearest connections
print("=== TOKUDEN AIRPORT EXPRESS (TX) — ALL STATIONS ===")
tx = data['private'].get('Tokuden Airport Express Line', {})
for s in tx.get('stations', []):
    print(f"\n  TX{s.get('sequence', '?'):02d}: {s['name_en']} ({s.get('name_jp', '')})")
    print(f"       {s['lat']:.4f}, {s['lon']:.4f}")
    nearby = []
    for other in all_stations:
        if other['line_name'] == 'Tokuden Airport Express Line':
            continue
        dist = haversine(s['lat'], s['lon'], other['lat'], other['lon'])
        if dist < 2.0:
            nearby.append((dist, other))
    nearby.sort(key=lambda x: x[0])
    for dist, other in nearby[:5]:
        print(f"       → {dist:.2f} km: {other['name_en']} — {other['system']} {other['line_code']} {other['line_name']}")

# Check Fukuden line — Yao station
print("\n\n=== FUKUDEN FUKUSHIMA AIRPORT LINE — YAO ===")
fukuden = data['private'].get('Fukuden Fukushima Airport Line', {})
for s in fukuden.get('stations', []):
    print(f"\n  {s['name_en']} — {s.get('lat', 'N/A')}, {s.get('lon', 'N/A')}")
    if s.get('lat'):
        nearby = []
        for other in all_stations:
            if other['line_name'] == 'Fukuden Fukushima Airport Line':
                continue
            dist = haversine(s['lat'], s['lon'], other['lat'], other['lon'])
            if dist < 5.0:
                nearby.append((dist, other))
        nearby.sort(key=lambda x: x[0])
        for dist, other in nearby[:5]:
            print(f"       → {dist:.2f} km: {other['name_en']} — {other['system']} {other['line_code']} {other['line_name']}")

# Check OR Fukushima Line — where does it start/end?
print("\n\n=== OR FUKUSHIMA LINE ===")
fuku_line = data['or'].get('OR Fukushima Line', {})
for s in fuku_line.get('stations', []):
    print(f"  {s['code']}: {s['name_en']} — {s['lat']:.4f}, {s['lon']:.4f}")
    nearby = []
    for other in all_stations:
        if other['line_name'] == 'OR Fukushima Line':
            continue
        dist = haversine(s['lat'], s['lon'], other['lat'], other['lon'])
        if dist < 1.0:
            nearby.append((dist, other))
    nearby.sort(key=lambda x: x[0])
    for dist, other in nearby[:3]:
        print(f"       → {dist:.2f} km: {other['name_en']} — {other['system']} {other['line_code']} {other['line_name']}")

# Check OR Main Line — does it pass near Fukushima Airport?
print("\n\n=== OR MAIN LINE — STATIONS NEAR FUKUSHIMA AIRPORT ===")
fa_lat, fa_lon = -17.161273, 157.795978
main_line = data['or'].get('OR Main Line', {})
for s in main_line.get('stations', []):
    dist = haversine(s['lat'], s['lon'], fa_lat, fa_lon)
    if dist < 20:
        print(f"  {s['code']}: {s['name_en']} — {dist:.1f} km from Fukushima Airport")

# Check OR Nishi-Harujima Main Line — near Fukushima?
print("\n\n=== OR NISHI-HARUJIMA MAIN LINE — STATIONS NEAR FUKUSHIMA AIRPORT ===")
nh_line = data['or'].get('OR Nishi-Harujima Main Line', {})
for s in nh_line.get('stations', []):
    dist = haversine(s['lat'], s['lon'], fa_lat, fa_lon)
    if dist < 20:
        print(f"  {s['code']}: {s['name_en']} — {dist:.1f} km from Fukushima Airport")

# Check OR Yonezawa-Fukushima Connector
print("\n\n=== OR YONEZAWA-FUKUSHIMA CONNECTOR ===")
yf_line = data['or'].get('OR Yonezawa - Fukushima Connector', {})
for s in yf_line.get('stations', []):
    print(f"  {s['code']}: {s['name_en']} — {s['lat']:.4f}, {s['lon']:.4f}")
    dist_to_fa = haversine(s['lat'], s['lon'], fa_lat, fa_lon)
    print(f"       {dist_to_fa:.1f} km from Fukushima Airport")
    nearby = []
    for other in all_stations:
        if other['line_name'] == 'OR Yonezawa - Fukushima Connector':
            continue
        dist = haversine(s['lat'], s['lon'], other['lat'], other['lon'])
        if dist < 1.0:
            nearby.append((dist, other))
    nearby.sort(key=lambda x: x[0])
    for dist, other in nearby[:3]:
        print(f"       → {dist:.2f} km: {other['name_en']} — {other['system']} {other['line_code']} {other['line_name']}")
