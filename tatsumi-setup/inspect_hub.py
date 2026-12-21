import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open('all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Check all sections for hub_info
for section in data:
    for line_code in data[section]:
        for station in data[section][line_code]:
            if 'hub_info' in station and station['hub_info']:
                print(f"[{section}/{line_code}] {station['code']} {station['name_en']} hub_info={station['hub_info']}")

# Also check what keys exist in station objects
print("\n--- Sample station keys ---")
for section in data:
    for line_code in data[section]:
        if data[section][line_code]:
            keys = list(data[section][line_code][0].keys())
            print(f"[{section}/{line_code}] keys: {keys}")
            break
