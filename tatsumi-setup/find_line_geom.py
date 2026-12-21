import json, sys
sys.stdout.reconfigure(encoding='utf-8')
with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
# Check if any station has line geometry data
for system in ['metro', 'or', 'private']:
    print(f'\n=== {system} ===')
    if system == 'metro':
        for code, stations in data[system].items():
            if stations:
                print(f'  {code}: {len(stations)} stations, keys: {list(stations[0].keys())}')
                break
    else:
        for name, ldata in data[system].items():
            if ldata.get('stations'):
                print(f'  {name}: {len(ldata["stations"])} stations, keys: {list(ldata["stations"][0].keys())}')
                break
