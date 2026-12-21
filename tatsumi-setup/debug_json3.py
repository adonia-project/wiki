import json, sys

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# OR structure: dict with 'code' and 'stations' keys
or_data = data.get('or', {})
first_key = list(or_data.keys())[0]
print(f"OR line '{first_key}':")
obj = or_data[first_key]
print(f"  code: {obj.get('code')}")
print(f"  stations count: {len(obj.get('stations', []))}")
if obj.get('stations'):
    s = obj['stations'][0]
    print(f"  first station keys: {list(s.keys())}")
    print(f"  first station: code={s.get('code')}, name_en={s.get('name_en')}, hub_info={s.get('hub_info')}, is_hub={s.get('is_hub')}")

# Private structure
priv_data = data.get('private', {})
first_key = list(priv_data.keys())[0]
obj = priv_data[first_key]
print(f"\nPrivate line '{first_key}':")
print(f"  code: {obj.get('code')}")
print(f"  stations count: {len(obj.get('stations', []))}")
if obj.get('stations'):
    s = obj['stations'][0]
    print(f"  first station keys: {list(s.keys())}")
    print(f"  first station: code={s.get('code')}, name_en={s.get('name_en')}, hub_info={s.get('hub_info')}, is_hub={s.get('is_hub')}")

# Check if metro stations have is_hub or hub_info
print("\nMetro M line hub info:")
for s in data['metro']['M'][:5]:
    print(f"  {s['code']}: {s.get('name_en')} is_hub={s.get('is_hub', 'N/A')} hub_info={s.get('hub_info', 'N/A')}")
    print(f"    keys: {list(s.keys())}")
