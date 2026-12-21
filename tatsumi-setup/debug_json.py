import json

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Check structure of OR and private
print("OR keys:", list(data.get('or', {}).keys()))
or_data = data.get('or', {})
for k, v in or_data.items():
    print(f"  OR line {k}: type={type(v)}, len={len(v) if isinstance(v, (list, dict)) else 'N/A'}")
    if isinstance(v, list) and len(v) > 0:
        print(f"    First element type: {type(v[0])}")
        if isinstance(v[0], dict):
            print(f"    First element keys: {list(v[0].keys())}")
            print(f"    First element: {v[0]}")
        elif isinstance(v[0], str):
            print(f"    First element: {v[0]}")
    elif isinstance(v, dict):
        print(f"    Dict keys: {list(v.keys())[:5]}")
    break

print("\nPrivate keys:", list(data.get('private', {}).keys()))
priv_data = data.get('private', {})
for k, v in priv_data.items():
    print(f"  Private line {k}: type={type(v)}, len={len(v) if isinstance(v, (list, dict)) else 'N/A'}")
    if isinstance(v, list) and len(v) > 0:
        print(f"    First element type: {type(v[0])}")
        if isinstance(v[0], dict):
            print(f"    First element keys: {list(v[0].keys())}")
            print(f"    First element: {v[0]}")
        elif isinstance(v[0], str):
            print(f"    First element: {v[0]}")
    elif isinstance(v, dict):
        print(f"    Dict keys: {list(v.keys())[:5]}")
    break
