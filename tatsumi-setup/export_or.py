import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

output = []
for line_name, line_data in data['or'].items():
    stations = line_data['stations']
    code = line_data['code']
    output.append(f'{code}: {line_name} - {len(stations)} stations')
    for s in stations:
        hub = s.get('hub_info', '')
        name_en = s['name_en']
        name_jp = s['name_jp']
        muni = s['municipality']
        pref = s['prefecture']
        lat = s['lat']
        lon = s['lon']
        sc = s['code']
        output.append(f'  {sc} | {name_en} | {name_jp} | {muni} | {pref} | hub={hub} | {lat},{lon}')

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\or_station_summary.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(output))
print('Done, wrote', len(output), 'lines')
