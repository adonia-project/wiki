import json, sys
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Get all OR stations with dashes
or_dashed = []
for line_name, ld in data['or'].items():
    for s in ld['stations']:
        if '-' in s.get('name_en', ''):
            s['_line'] = line_name
            or_dashed.append(s)

print(f"OR stations with dashes: {len(or_dashed)}")
print()

# Categorize the dash patterns
suffix_groups = defaultdict(list)
for s in or_dashed:
    name = s['name_en']
    # Extract the part after the last dash
    parts = name.split('-')
    suffix = parts[-1].lower()
    suffix_groups[suffix].append(s)

# Print grouped by suffix
print("=== DASH STATIONS BY SUFFIX ===\n")
for suffix in sorted(suffix_groups.keys(), key=lambda x: -len(suffix_groups[x])):
    stations = suffix_groups[suffix]
    print(f"  -{suffix} ({len(stations)}):")
    for s in sorted(stations, key=lambda x: x['name_en']):
        jp = s.get('name_jp', '???')
        print(f"    {s['name_en']:35s} | {jp:12s} | {s['_line']}")
    print()
