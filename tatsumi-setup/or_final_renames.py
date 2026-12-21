import json, sys
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

or_dashed = []
for line_name, ld in data['or'].items():
    for s in ld['stations']:
        if '-' in s.get('name_en', ''):
            s['_line'] = line_name
            or_dashed.append(s)

keep = []
renames = []

for s in or_dashed:
    name = s['name_en']
    jp = s.get('name_jp', '')
    line = s['_line']

    if name.startswith('Hon-') or name.startswith('Shin-'):
        keep.append((name, jp, line)); continue
    if 'Airport' in name:
        keep.append((name, jp, line)); continue
    if 'Okami-' in name and 'Tobu' not in name:
        keep.append((name, jp, line)); continue

    parts = name.split('-')
    if len(parts) == 2 and parts[0] in ['Higashi', 'Minami', 'Kita', 'Nishi']:
        keep.append((name, jp, line)); continue
    if len(parts) >= 3:
        keep.append((name, jp, line)); continue
    if name in ('Hozumi-Oiwake', 'Akitetsu-Tokai', 'Imaichi-Meimon'):
        keep.append((name, jp, line)); continue

    new_name = name.replace('-', '').lower()
    # Capitalize first letter
    new_name = new_name[0].upper() + new_name[1:]
    renames.append((name, new_name, jp, line))

print(f"KEEP DASH: {len(keep)}")
for name, jp, line in sorted(keep, key=lambda x: x[0]):
    print(f"  {name:35s} | {jp}")

print(f"\nRENAME ({len(renames)}):")
for old, new, jp, line in sorted(renames, key=lambda x: x[0]):
    print(f"  {old:35s} → {new:35s} | {jp}")
