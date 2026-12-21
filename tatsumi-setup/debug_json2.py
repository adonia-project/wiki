import json

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Check structure of OR and private
or_data = data.get('or', {})
first_key = list(or_data.keys())[0]
print(f"OR line '{first_key}':")
print(json.dumps(or_data[first_key], indent=2, ensure_ascii=False)[:500])

priv_data = data.get('private', {})
first_key = list(priv_data.keys())[0]
print(f"\nPrivate line '{first_key}':")
print(json.dumps(priv_data[first_key], indent=2, ensure_ascii=False)[:500])
