import json, sys
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Count dashes per system
systems = {
    'Metro': data['metro'],
    'OR': data['or'],
    'Private': data['private'],
}

for sys_name, sys_data in systems.items():
    print(f"\n{'='*60}")
    print(f"  {sys_name}")
    print(f"{'='*60}")

    if sys_name == 'Metro':
        stations = []
        for code, ss in sys_data.items():
            for s in ss:
                s['_line'] = f'Metro {code}'
                stations.append(s)
    elif sys_name == 'OR':
        stations = []
        for name, ld in sys_data.items():
            for s in ld['stations']:
                s['_line'] = name
                stations.append(s)
    else:
        stations = []
        for name, ld in sys_data.items():
            for s in ld['stations']:
                s['_line'] = name
                stations.append(s)

    total = len(stations)
    with_dash = [s for s in stations if '-' in s.get('name_en', '')]
    no_dash = [s for s in stations if '-' not in s.get('name_en', '')]
    no_jp = [s for s in stations if not s.get('name_jp') or s.get('name_jp') == 'None' or s.get('name_jp') == '']

    print(f"  Total: {total}")
    print(f"  With dash: {len(with_dash)} ({len(with_dash)/total*100:.0f}%)")
    print(f"  Without dash: {len(no_dash)} ({len(no_dash)/total*100:.0f}%)")
    print(f"  No kanji: {len(no_jp)}")

    # Count dash segments
    dash_counts = defaultdict(int)
    for s in with_dash:
        count = s['name_en'].count('-')
        dash_counts[count] += 1
    print(f"  Dash distribution: {dict(sorted(dash_counts.items()))}")

    # List all dashed stations
    print(f"\n  --- STATIONS WITH DASHES ({len(with_dash)}) ---")
    for s in sorted(with_dash, key=lambda x: x['name_en']):
        jp = s.get('name_jp', '???')
        if not jp or jp == 'None':
            jp = '*** NO KANJI ***'
        print(f"    {s['name_en']:40s} | {jp:20s} | {s['_line']}")

    # Also list stations with no kanji
    if no_jp:
        print(f"\n  --- STATIONS WITH NO KANJI ({len(no_jp)}) ---")
        for s in sorted(no_jp, key=lambda x: x.get('name_en', '')):
            print(f"    {s.get('name_en', '???'):40s} | {s['_line']}")
