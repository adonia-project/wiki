import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open('all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

m = data['metro']['M']
for s in m:
    hub = s.get('hub_info', '')
    print(f"{s['code']} | {s['name_en']} | ward={s['ward']} | hub_info={hub}")
