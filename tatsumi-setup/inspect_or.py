import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open('all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Check OR structure
print("=== OR section ===")
or_data = data['or']
for key in list(or_data.keys())[:3]:
    val = or_data[key]
    print(f"\nOR key: {key}")
    print(f"  Type: {type(val)}")
    if isinstance(val, dict):
        print(f"  Sub-keys: {list(val.keys())}")
        for sub_key in list(val.keys())[:2]:
            sub_val = val[sub_key]
            print(f"    {sub_key}: type={type(sub_val)}")
            if isinstance(sub_val, list) and sub_val:
                print(f"      First item: {json.dumps(sub_val[0], indent=2, ensure_ascii=False)}")
            elif isinstance(sub_val, dict):
                print(f"      Keys: {list(sub_val.keys())}")

print("\n\n=== Private section ===")
priv_data = data['private']
for key in list(priv_data.keys())[:3]:
    val = priv_data[key]
    print(f"\nPrivate key: {key}")
    print(f"  Type: {type(val)}")
    if isinstance(val, dict):
        print(f"  Sub-keys: {list(val.keys())}")
        for sub_key in list(val.keys())[:2]:
            sub_val = val[sub_key]
            print(f"    {sub_key}: type={type(sub_val)}")
            if isinstance(sub_val, list) and sub_val:
                print(f"      First item: {json.dumps(sub_val[0], indent=2, ensure_ascii=False)}")
            elif isinstance(sub_val, dict):
                print(f"      Keys: {list(sub_val.keys())}")
