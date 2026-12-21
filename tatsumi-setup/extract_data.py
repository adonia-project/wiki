import json

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print('Top-level keys:', list(data.keys()))
print('Metro lines:', list(data['metro'].keys()) if 'metro' in data else 'N/A')

for line_code in ['M', 'B']:
    if line_code in data.get('metro', {}):
        stations = data['metro'][line_code]
        print(f'\nLine {line_code}: {len(stations)} stations')
        for s in stations:
            hub = s.get('hub_info', 'N/A')
            print(f'  {s["code"]}: {s["name_en"]} | ward={s.get("ward","")} | hub_info={hub}')
