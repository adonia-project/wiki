import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Check Toukai Main Line
print("=== TOUKAI MAIN LINE ===")
for s in data['private']['Toukai Main Line'].get('stations', [])[:5]:
    print(f"  {s.get('code','')}: {s.get('name_en','')} ({s.get('name_jp','')}) lat={s.get('lat','')} lon={s.get('lon','')}")

# Check Tokuden Main Line
print("\n=== TOKUDEN MAIN LINE ===")
for s in data['private']['Tokuden Main Line'].get('stations', [])[:5]:
    print(f"  {s.get('code','')}: {s.get('name_en','')} ({s.get('name_jp','')}) lat={s.get('lat','')} lon={s.get('lon','')}")

# Check N line (Nagata)
print("\n=== N (NAGATA) LINE ===")
for s in data['metro']['N']:
    print(f"  {s['code']}: {s['name_en']} lat={s['lat']} lon={s['lon']}")

# Check T line around stations 26-52
print("\n=== T (TOZAI) LINE stations 26-52 ===")
for s in data['metro']['T']:
    if 26 <= s['sequence'] <= 52:
        print(f"  {s['code']}: {s['name_en']} lat={s['lat']} lon={s['lon']}")

# Check S line (Shitayanagi)
print("\n=== S (SHITAYANAGI) LINE ===")
for s in data['metro']['S']:
    print(f"  {s['code']}: {s['name_en']} lat={s['lat']} lon={s['lon']}")

# Check P line (Port Town)
print("\n=== P (PORT TOWN) LINE ===")
for s in data['metro']['P']:
    print(f"  {s['code']}: {s['name_en']} lat={s['lat']} lon={s['lon']}")

# Check N line (Nagata)
print("\n=== N (NAGATA) LINE ===")
for s in data['metro']['N']:
    print(f"  {s['code']}: {s['name_en']} lat={s['lat']} lon={s['lon']}")
