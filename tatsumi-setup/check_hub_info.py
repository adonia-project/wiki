import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Check all hub_info fields for OR and private stations
print("=== OR STATIONS WITH HUB_INFO ===")
for line_name, line_data in data.get('or', {}).items():
    for s in line_data.get('stations', []):
        if s.get('hub_info'):
            print(f"  [{line_name}] {s.get('code','')}: {s.get('name_en','')} -> hub_info: {s.get('hub_info')}")

print("\n=== PRIVATE STATIONS WITH HUB_INFO ===")
for line_name, line_data in data.get('private', {}).items():
    for s in line_data.get('stations', []):
        if s.get('hub_info'):
            print(f"  [{line_name}] {s.get('code','')}: {s.get('name_en','')} -> hub_info: {s.get('hub_info')}")
