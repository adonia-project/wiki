import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Check C line (Chuo) around stations 21
print("=== C (CHUO) LINE stations 18-22 ===")
for s in data['metro']['C']:
    if 18 <= s['sequence'] <= 22:
        print(f"  {s['code']}: {s['name_en']} lat={s['lat']} lon={s['lon']}")

# Check D line (Tedorigawa) around stations 16-22
print("\n=== D (TEDORIGAWA) LINE stations 16-22 ===")
for s in data['metro']['D']:
    if 16 <= s['sequence'] <= 22:
        print(f"  {s['code']}: {s['name_en']} lat={s['lat']} lon={s['lon']}")

# Check K line (Tokuyama) around stations 11-12
print("\n=== K (TOKUYAMA) LINE stations 11-12 ===")
for s in data['metro']['K']:
    if 11 <= s['sequence'] <= 12:
        print(f"  {s['code']}: {s['name_en']} lat={s['lat']} lon={s['lon']}")

# Check A line (Asahi) around stations 01, 05, 21
print("\n=== A (ASAHI) LINE stations 01, 05, 21 ===")
for s in data['metro']['A']:
    if s['sequence'] in [1, 5, 21]:
        print(f"  {s['code']}: {s['name_en']} lat={s['lat']} lon={s['lon']}")

# Check H line (Hitotsubashi) around station 20
print("\n=== H (HITOTSUBASHI) LINE station 20 ===")
for s in data['metro']['H']:
    if s['sequence'] == 20:
        print(f"  {s['code']}: {s['name_en']} lat={s['lat']} lon={s['lon']}")

# Check G line (Tokushige) around stations 01, 21, 25
print("\n=== G (TOKUSHIGE) LINE stations 01, 21, 25 ===")
for s in data['metro']['G']:
    if s['sequence'] in [1, 21, 25]:
        print(f"  {s['code']}: {s['name_en']} lat={s['lat']} lon={s['lon']}")
