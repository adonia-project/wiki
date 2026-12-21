import json
from collections import defaultdict

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Build a coordinate -> stations map for all lines
coord_map = defaultdict(list)

# Metro lines
for line_code, stations in data.get('metro', {}).items():
    for s in stations:
        key = (round(s['lat'], 4), round(s['lon'], 4))
        coord_map[key].append({
            'system': 'metro',
            'line_code': line_code,
            'code': s['code'],
            'name_en': s['name_en'],
            'name_jp': s.get('name_jp', ''),
            'sequence': s['sequence']
        })

# OR lines
for line_name, line_data in data.get('or', {}).items():
    stations = line_data.get('stations', [])
    line_code = line_data.get('code', '')
    for s in stations:
        key = (round(s['lat'], 4), round(s['lon'], 4))
        coord_map[key].append({
            'system': 'or',
            'line_code': line_code,
            'line_name': line_name,
            'code': s.get('code', ''),
            'name_en': s.get('name_en', ''),
            'name_jp': s.get('name_jp', ''),
            'sequence': s.get('sequence', 0)
        })

# Private lines
for line_name, line_data in data.get('private', {}).items():
    stations = line_data.get('stations', [])
    line_code = line_data.get('code', '')
    for s in stations:
        key = (round(s['lat'], 4), round(s['lon'], 4))
        coord_map[key].append({
            'system': 'private',
            'line_code': line_code,
            'line_name': line_name,
            'code': s.get('code', ''),
            'name_en': s.get('name_en', ''),
            'name_jp': s.get('name_jp', ''),
            'sequence': s.get('sequence', 0)
        })

# Now specifically for M and B lines
print("=== MIYOSHI LINE (M) TRANSFERS ===")
for s in data['metro']['M']:
    key = (round(s['lat'], 4), round(s['lon'], 4))
    transfers = [t for t in coord_map[key] if not (t['system'] == 'metro' and t['line_code'] == 'M' and t['code'] == s['code'])]
    if transfers:
        print(f"\nM{s['sequence']:02d} {s['name_en']}:")
        for t in transfers:
            print(f"  -> [{t['system']}] {t.get('line_name', t['line_code'])} (code={t['line_code']}) - {t['code']}: {t['name_en']}")

print("\n\n=== NANBOKU LINE (B) TRANSFERS ===")
for s in data['metro']['B']:
    key = (round(s['lat'], 4), round(s['lon'], 4))
    transfers = [t for t in coord_map[key] if not (t['system'] == 'metro' and t['line_code'] == 'B' and t['code'] == s['code'])]
    if transfers:
        print(f"\nB{s['sequence']:02d} {s['name_en']}:")
        for t in transfers:
            print(f"  -> [{t['system']}] {t.get('line_name', t['line_code'])} (code={t['line_code']}) - {t['code']}: {t['name_en']}")
