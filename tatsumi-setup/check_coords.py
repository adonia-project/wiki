import json, sys, math
sys.stdout.reconfigure(encoding='utf-8')

with open('all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

def distance(s1, s2):
    return math.sqrt((s1['lat'] - s2['lat'])**2 + (s1['lon'] - s2['lon'])**2)

m_stations = data['metro']['M']

# Check M24 coordinates vs D16 and D17
for ms in m_stations:
    if ms['code'] == 'M24':
        print(f"M24 {ms['name_en']} lat={ms['lat']} lon={ms['lon']}")
        for d_s in data['metro']['D']:
            d = distance(ms, d_s)
            if d < 0.01:
                print(f"  D{d_s['code'][1:]} {d_s['name_en']} dist={d:.6f} lat={d_s['lat']} lon={d_s['lon']}")

# Check M20 coordinates vs C17 and C18
for ms in m_stations:
    if ms['code'] == 'M20':
        print(f"\nM20 {ms['name_en']} lat={ms['lat']} lon={ms['lon']}")
        for c_s in data['metro']['C']:
            d = distance(ms, c_s)
            if d < 0.01:
                print(f"  C{c_s['code'][1:]} {c_s['name_en']} dist={d:.6f} lat={c_s['lat']} lon={c_s['lon']}")

# Check M14 coordinates vs OR Iwashi Line W01 and OR Okami Loop Line L05
for ms in m_stations:
    if ms['code'] == 'M14':
        print(f"\nM14 {ms['name_en']} lat={ms['lat']} lon={ms['lon']}")
        # Check OR Iwashi Line
        for s in data['or'].get('OR Iwashi Line', {}).get('stations', []):
            d = distance(ms, s)
            if d < 0.01:
                print(f"  OR Iwashi {s['code']} {s['name_en']} dist={d:.6f} hub={s.get('hub_info','')}")
        # Check OR Okami Loop Line
        for s in data['or'].get('OR Okami Loop Line', {}).get('stations', []):
            d = distance(ms, s)
            if d < 0.01:
                print(f"  OR Loop {s['code']} {s['name_en']} dist={d:.6f} hub={s.get('hub_info','')}")

# Check M22 coordinates vs Tokuden Sakae Line
for ms in m_stations:
    if ms['code'] == 'M22':
        print(f"\nM22 {ms['name_en']} lat={ms['lat']} lon={ms['lon']}")
        for s in data['private'].get('Tokuden Sakae Line', {}).get('stations', []):
            d = distance(ms, s)
            if d < 0.01:
                print(f"  Tokuden Sakae {s['code']} {s['name_en']} dist={d:.6f} hub={s.get('hub_info','')}")

# Check M16 coordinates vs OR Main Line and Tokuden Sakae Line
for ms in m_stations:
    if ms['code'] == 'M16':
        print(f"\nM16 {ms['name_en']} lat={ms['lat']} lon={ms['lon']}")
        for s in data['or'].get('OR Main Line', {}).get('stations', []):
            d = distance(ms, s)
            if d < 0.01:
                print(f"  OR Main {s['code']} {s['name_en']} dist={d:.6f} hub={s.get('hub_info','')}")
        for s in data['private'].get('Tokuden Sakae Line', {}).get('stations', []):
            d = distance(ms, s)
            if d < 0.01:
                print(f"  Tokuden Sakae {s['code']} {s['name_en']} dist={d:.6f} hub={s.get('hub_info','')}")

# Check M19 coordinates vs all OR/private
for ms in m_stations:
    if ms['code'] == 'M19':
        print(f"\nM19 {ms['name_en']} lat={ms['lat']} lon={ms['lon']}")
        for section in ['or', 'private']:
            for line_name in data[section]:
                for s in data[section][line_name].get('stations', []):
                    d = distance(ms, s)
                    if d < 0.005:
                        print(f"  {section}/{line_name} {s['code']} {s['name_en']} dist={d:.6f} hub={s.get('hub_info','')}")

# Check M20 coordinates vs all OR/private
for ms in m_stations:
    if ms['code'] == 'M20':
        print(f"\nM20 {ms['name_en']} lat={ms['lat']} lon={ms['lon']}")
        for section in ['or', 'private']:
            for line_name in data[section]:
                for s in data[section][line_name].get('stations', []):
                    d = distance(ms, s)
                    if d < 0.005:
                        print(f"  {section}/{line_name} {s['code']} {s['name_en']} dist={d:.6f} hub={s.get('hub_info','')}")

# Check M35 Otori and M36 Iyonada - they have (M) tags but no transfers found
# Check if there are OR/private stations nearby
for ms in m_stations:
    if ms['code'] in ['M35', 'M36']:
        print(f"\n{ms['code']} {ms['name_en']} lat={ms['lat']} lon={ms['lon']}")
        for section in ['or', 'private']:
            for line_name in data[section]:
                for s in data[section][line_name].get('stations', []):
                    d = distance(ms, s)
                    if d < 0.005:
                        print(f"  {section}/{line_name} {s['code']} {s['name_en']} dist={d:.6f} hub={s.get('hub_info','')}")

# Check all M stations for nearby OR/private stations within 0.002 degrees
print("\n\n=== ALL M STATIONS WITH NEARBY OR/PRIVATE ===")
for ms in m_stations:
    nearby = []
    for section in ['or', 'private']:
        for line_name in data[section]:
            for s in data[section][line_name].get('stations', []):
                d = distance(ms, s)
                if d < 0.002:
                    nearby.append((section, line_name, s['code'], s['name_en'], d, s.get('hub_info', '')))
    if nearby:
        print(f"\n{ms['code']} {ms['name_en']}:")
        for (sec, ln, code, name, d, hub) in nearby:
            print(f"  {sec}/{ln} {code} {name} dist={d:.6f} hub={hub}")
