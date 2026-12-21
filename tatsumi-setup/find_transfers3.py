import json
from collections import defaultdict
import math

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Build a list of all stations with their coordinates
all_stations = []

# Metro lines
for line_code, stations in data.get('metro', {}).items():
    for s in stations:
        all_stations.append({
            'system': 'metro',
            'line_code': line_code,
            'code': s['code'],
            'name_en': s['name_en'],
            'name_jp': s.get('name_jp', ''),
            'lat': s['lat'],
            'lon': s['lon'],
            'sequence': s['sequence']
        })

# OR lines
for line_name, line_data in data.get('or', {}).items():
    stations = line_data.get('stations', [])
    line_code = line_data.get('code', '')
    for s in stations:
        all_stations.append({
            'system': 'or',
            'line_code': line_code,
            'line_name': line_name,
            'code': s.get('code', ''),
            'name_en': s.get('name_en', ''),
            'name_jp': s.get('name_jp', ''),
            'lat': s.get('lat', 0),
            'lon': s.get('lon', 0),
            'sequence': s.get('sequence', 0)
        })

# Private lines
for line_name, line_data in data.get('private', {}).items():
    stations = line_data.get('stations', [])
    line_code = line_data.get('code', '')
    for s in stations:
        all_stations.append({
            'system': 'private',
            'line_code': line_code,
            'line_name': line_name,
            'code': s.get('code', ''),
            'name_en': s.get('name_en', ''),
            'name_jp': s.get('name_jp', ''),
            'lat': s.get('lat', 0),
            'lon': s.get('lon', 0),
            'sequence': s.get('sequence', 0)
        })

def dist(s1, s2):
    return math.sqrt((s1['lat'] - s2['lat'])**2 + (s1['lon'] - s2['lon'])**2)

# For each M and B station, find nearby stations from other lines
threshold = 0.005  # about 500m

print("=== MIYOSHI LINE (M) TRANSFERS ===")
for s in data['metro']['M']:
    nearby = []
    for t in all_stations:
        if t['system'] == 'metro' and t['line_code'] == 'M':
            continue
        d = dist(s, t)
        if d < threshold:
            nearby.append((d, t))
    if nearby:
        nearby.sort(key=lambda x: x[0])
        print(f"\nM{s['sequence']:02d} {s['name_en']} ({s['lat']}, {s['lon']}):")
        for d, t in nearby:
            print(f"  -> [{t['system']}] {t.get('line_name', t['line_code'])} (code={t['line_code']}) - {t['code']}: {t['name_en']} (dist={d:.6f})")

print("\n\n=== NANBOKU LINE (B) TRANSFERS ===")
for s in data['metro']['B']:
    nearby = []
    for t in all_stations:
        if t['system'] == 'metro' and t['line_code'] == 'B':
            continue
        d = dist(s, t)
        if d < threshold:
            nearby.append((d, t))
    if nearby:
        nearby.sort(key=lambda x: x[0])
        print(f"\nB{s['sequence']:02d} {s['name_en']} ({s['lat']}, {s['lon']}):")
        for d, t in nearby:
            print(f"  -> [{t['system']}] {t.get('line_name', t['line_code'])} (code={t['line_code']}) - {t['code']}: {t['name_en']} (dist={d:.6f})")
