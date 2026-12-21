import json

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Check Sugitetsu Main Line stations
print("=== SUGITETSU MAIN LINE ===")
for s in data['private']['Sugitetsu Main Line'].get('stations', []):
    print(f"  {s.get('code','')}: {s.get('name_en','')} ({s.get('name_jp','')}) lat={s.get('lat','')} lon={s.get('lon','')}")

# Check Tokuden Sakae Line
print("\n=== TOKUDEN SAKAE LINE ===")
for s in data['private']['Tokuden Sakae Line'].get('stations', []):
    print(f"  {s.get('code','')}: {s.get('name_en','')} ({s.get('name_jp','')}) lat={s.get('lat','')} lon={s.get('lon','')}")

# Check Matsubara Electric Railway
print("\n=== MATSUBARA ELECTRIC RAILWAY ===")
for s in data['private']['Matsubara Electric Railway'].get('stations', []):
    print(f"  {s.get('code','')}: {s.get('name_en','')} ({s.get('name_jp','')}) lat={s.get('lat','')} lon={s.get('lon','')}")

# Check Matsubara Electric Railway Senri Line
print("\n=== MATSUBARA ELECTRIC RAILWAY SENRI LINE ===")
for s in data['private']['Matsubara Electric Railway Senri Line'].get('stations', []):
    print(f"  {s.get('code','')}: {s.get('name_en','')} ({s.get('name_jp','')}) lat={s.get('lat','')} lon={s.get('lon','')}")

# Check Akitetsu Akita Line
print("\n=== AKITETSU AKITA LINE ===")
for s in data['private']['Akitetsu Akita Line'].get('stations', [])[:5]:
    print(f"  {s.get('code','')}: {s.get('name_en','')} ({s.get('name_jp','')}) lat={s.get('lat','')} lon={s.get('lon','')}")

# Check Sanshi Main Line
print("\n=== SANSHI MAIN LINE ===")
for s in data['private']['Sanshi Main Line'].get('stations', [])[:5]:
    print(f"  {s.get('code','')}: {s.get('name_en','')} ({s.get('name_jp','')}) lat={s.get('lat','')} lon={s.get('lon','')}")

# Check Yometsu Main Line
print("\n=== YOMETSU MAIN LINE ===")
for s in data['private']['Yometsu Main Line'].get('stations', [])[:5]:
    print(f"  {s.get('code','')}: {s.get('name_en','')} ({s.get('name_jp','')}) lat={s.get('lat','')} lon={s.get('lon','')}")

# Check Fukukyu Fukushima Line
print("\n=== FUKUKYU FUKUSHIMA LINE ===")
for s in data['private']['Fukukyu Fukushima Line'].get('stations', [])[:5]:
    print(f"  {s.get('code','')}: {s.get('name_en','')} ({s.get('name_jp','')}) lat={s.get('lat','')} lon={s.get('lon','')}")

# Check Okaden Toyohama Line
print("\n=== OKADEN TOYOHAMA LINE ===")
for s in data['private']['Okaden Toyohama Line'].get('stations', [])[-5:]:
    print(f"  {s.get('code','')}: {s.get('name_en','')} ({s.get('name_jp','')}) lat={s.get('lat','')} lon={s.get('lon','')}")

# Check OR Iwashi Line
print("\n=== OR IWASHI LINE ===")
for s in data['or']['OR Iwashi Line'].get('stations', [])[:5]:
    print(f"  {s.get('code','')}: {s.get('name_en','')} ({s.get('name_jp','')}) lat={s.get('lat','')} lon={s.get('lon','')}")

# Check OR Iyo Line
print("\n=== OR IYO LINE ===")
for s in data['or']['OR Iyo Line'].get('stations', [])[:5]:
    print(f"  {s.get('code','')}: {s.get('name_en','')} ({s.get('name_jp','')}) lat={s.get('lat','')} lon={s.get('lon','')}")

# Check OR Main Line
print("\n=== OR MAIN LINE ===")
for s in data['or']['OR Main Line'].get('stations', [])[:5]:
    print(f"  {s.get('code','')}: {s.get('name_en','')} ({s.get('name_jp','')}) lat={s.get('lat','')} lon={s.get('lon','')}")

# Check OR Okami Loop Line
print("\n=== OR OKAMI LOOP LINE ===")
for s in data['or']['OR Okami Loop Line'].get('stations', [])[:5]:
    print(f"  {s.get('code','')}: {s.get('name_en','')} ({s.get('name_jp','')}) lat={s.get('lat','')} lon={s.get('lon','')}")

# Check OR Minato Line
print("\n=== OR MINATO LINE ===")
for s in data['or']['OR Minato Line'].get('stations', []):
    print(f"  {s.get('code','')}: {s.get('name_en','')} ({s.get('name_jp','')}) lat={s.get('lat','')} lon={s.get('lon','')}")
