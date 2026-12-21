import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open('all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Check all sections for hub_info
found_any = False
for section in data:
    for line_code in data[section]:
        stations = data[section][line_code]
        if not isinstance(stations, list):
            print(f"[{section}/{line_code}] NOT A LIST: {type(stations)}")
            continue
        for station in stations:
            if 'hub_info' in station and station['hub_info']:
                print(f"[{section}/{line_code}] {station['code']} {station['name_en']} hub_info={station['hub_info']}")
                found_any = True

if not found_any:
    print("No hub_info found anywhere in the JSON!")

# Check structure of OR and private sections
print("\n--- OR section keys ---")
for line_code in data.get('or', {}):
    stations = data['or'][line_code]
    if isinstance(stations, list) and stations:
        print(f"  OR/{line_code}: first station keys = {list(stations[0].keys())}")
        break

print("\n--- Private section keys ---")
for line_code in data.get('private', {}):
    stations = data['private'][line_code]
    if isinstance(stations, list) and stations:
        print(f"  Private/{line_code}: first station keys = {list(stations[0].keys())}")
        break

# Check if there's a separate transfers/hubs section
print("\n--- All top-level keys ---")
print(list(data.keys()))
