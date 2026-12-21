import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

for line_name, line_data in data['metro'].items():
    # line_data is a list of stations
    if isinstance(line_data, list):
        stations = line_data
        if stations:
            first = stations[0]
            last = stations[-1]
            print(f'{line_name}: {len(stations)} stations, first={first.get("code","")} {first.get("name_en","")}, last={last.get("code","")} {last.get("name_en","")}')
    elif isinstance(line_data, dict):
        code = line_data.get('code', 'N/A')
        stations = line_data.get('stations', [])
        if stations:
            first = stations[0]
            last = stations[-1]
            print(f'{code}: {line_name} - {len(stations)} stations, first={first.get("code","")} {first.get("name_en","")}, last={last.get("code","")} {last.get("name_en","")}')
