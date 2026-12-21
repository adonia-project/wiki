import json, sys, re
sys.stdout.reconfigure(encoding='utf-8')
with open('all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Check OR lines for hub_info mentioning N line
for or_name, or_data in data['or'].items():
    for station in or_data['stations']:
        hub_info = station.get('hub_info', '')
        if hub_info and re.search(r'N\d{2}', str(hub_info)):
            name_en = station.get('name_en', '')
            print(f'OR {or_name}: {name_en} - hub_info: {hub_info}')

# Check private lines for hub_info mentioning N line
for priv_name, priv_data in data['private'].items():
    for station in priv_data['stations']:
        hub_info = station.get('hub_info', '')
        if hub_info and re.search(r'N\d{2}', str(hub_info)):
            name_en = station.get('name_en', '')
            print(f'Private {priv_name}: {name_en} - hub_info: {hub_info}')
