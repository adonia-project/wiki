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

# Rule: remove dashes by joining the parts into one word
# BUT keep dashes for:
# - Hon- prefix (standard Japanese: Hon-Yamagata)
# - Shin- prefix (standard Japanese: Shin-Yamagata)
# - Okami-Tobu Airport (proper noun compound)
# - Directional prefixes on REAL city names (Higashi-Okazaki, Minami-Niihama — these are real JR-style)
# - Multi-word geographic compounds (Hozumi-Oiwake, Nishi-Mitsu-Minato)

renames = []
keep = []

for s in or_dashed:
    name = s['name_en']
    jp = s.get('name_jp', '')
    line = s['_line']

    # Keep dash cases:
    if name.startswith('Hon-') or name.startswith('Shin-'):
        keep.append((name, jp, line, 'Hon/Shin prefix — standard Japanese'))
        continue
    if 'Airport' in name:
        keep.append((name, jp, line, 'Airport name'))
        continue
    if 'Okami-' in name and 'Tobu' not in name:
        # Okami-Tobe etc — keep as is
        keep.append((name, jp, line, 'Okami prefix'))
        continue

    # Directional prefix + real city name: keep dash
    # Real city names: Okazaki, Niihama, Kawanoe, Yanai, Kudamatsu, Gamagori, Toyohama, Tomioka, Asuke, Nishio, Akita
    real_cities = ['Okazaki', 'Niihama', 'Kawanoe', 'Yanai', 'Kudamatsu', 'Gamagori',
                   'Toyohama', 'Tomioka', 'Asuke', 'Nishio', 'Akita', 'Horai',
                   'Takanoko', 'Kume', 'Mitsuminato']
    parts = name.split('-')
    if len(parts) == 2 and parts[0] in ['Higashi', 'Minami', 'Kita', 'Nishi']:
        if parts[1] in real_cities:
            keep.append((name, jp, line, f'Directional + real city ({parts[0]}-{parts[1]})'))
            continue
        # Directional + fictional name — also keep, this is standard
        keep.append((name, jp, line, f'Directional prefix ({parts[0]}-{parts[1]})'))
        continue

    # Multi-word geographic compounds (3+ parts): keep
    if len(parts) >= 3:
        keep.append((name, jp, line, 'Multi-word compound'))
        continue

    # Hozumi-Oiwake: keep (two distinct place names joined)
    if name == 'Hozumi-Oiwake':
        keep.append((name, jp, line, 'Two place names joined'))
        continue

    # Akitetsu-Tokai: keep (company name + destination)
    if name == 'Akitetsu-Tokai':
        keep.append((name, jp, line, 'Company + destination'))
        continue

    # Everything else: remove dash, join into one word
    new_name = name.replace('-', '')
    renames.append((name, new_name, jp, line))

print(f"OR dash stations: {len(or_dashed)}")
print(f"  Keep dash: {len(keep)}")
print(f"  Remove dash (rename): {len(renames)}")

print(f"\n=== KEEP DASH ({len(keep)}) ===\n")
for name, jp, line, reason in sorted(keep, key=lambda x: x[0]):
    print(f"  {name:35s} | {jp:12s} | {line} — {reason}")

print(f"\n=== REMOVE DASH ({len(renames)}) ===\n")
for old, new, jp, line in sorted(renames, key=lambda x: x[0]):
    print(f"  {old:35s} → {new:35s} | {jp:12s} | {line}")
