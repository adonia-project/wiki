import json, sys, math
sys.stdout.reconfigure(encoding='utf-8')

with open('all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

def distance(s1, s2):
    return math.sqrt((s1['lat'] - s2['lat'])**2 + (s1['lon'] - s2['lon'])**2)

m_stations = data['metro']['M']

# Print all M station coordinates
for ms in m_stations:
    print(f"{ms['code']} {ms['name_en']} lat={ms['lat']:.10f} lon={ms['lon']:.10f}")

# Check M23 vs M25 vs O03
print("\n=== M23 vs M25 vs O03 ===")
for ms in m_stations:
    if ms['code'] in ['M23', 'M25']:
        print(f"{ms['code']} {ms['name_en']} lat={ms['lat']:.10f} lon={ms['lon']:.10f}")
        for s in data['or'].get('OR Main Line', {}).get('stations', []):
            d = distance(ms, s)
            if d < 0.01:
                print(f"  OR Main {s['code']} {s['name_en']} dist={d:.6f} hub={s.get('hub_info','')}")

# Also check M22 vs OR Okami Loop Line L03 Mugishima
print("\n=== M22 vs OR Loop L03 ===")
for ms in m_stations:
    if ms['code'] == 'M22':
        print(f"M22 {ms['name_en']} lat={ms['lat']:.10f} lon={ms['lon']:.10f}")
        for s in data['or'].get('OR Okami Loop Line', {}).get('stations', []):
            d = distance(ms, s)
            if d < 0.002:
                print(f"  OR Loop {s['code']} {s['name_en']} dist={d:.6f} hub={s.get('hub_info','')}")

# Check M34 vs OR Minato Line V04
print("\n=== M34 vs OR Minato V04 ===")
for ms in m_stations:
    if ms['code'] == 'M34':
        print(f"M34 {ms['name_en']} lat={ms['lat']:.10f} lon={ms['lon']:.10f}")
        for s in data['or'].get('OR Minato Line', {}).get('stations', []):
            d = distance(ms, s)
            if d < 0.005:
                print(f"  OR Minato {s['code']} {s['name_en']} dist={d:.6f} hub={s.get('hub_info','')}")

# Check M36 vs OR Minato Line V02
print("\n=== M36 vs OR Minato V02 ===")
for ms in m_stations:
    if ms['code'] == 'M36':
        print(f"M36 {ms['name_en']} lat={ms['lat']:.10f} lon={ms['lon']:.10f}")
        for s in data['or'].get('OR Minato Line', {}).get('stations', []):
            d = distance(ms, s)
            if d < 0.005:
                print(f"  OR Minato {s['code']} {s['name_en']} dist={d:.6f} hub={s.get('hub_info','')}")

# Check M26 vs Okaden Toyohama OT35
print("\n=== M26 vs Okaden OT35 ===")
for ms in m_stations:
    if ms['code'] == 'M26':
        print(f"M26 {ms['name_en']} lat={ms['lat']:.10f} lon={ms['lon']:.10f}")
        for s in data['private'].get('Okaden Toyohama Line', {}).get('stations', []):
            d = distance(ms, s)
            if d < 0.005:
                print(f"  Okaden {s['code']} {s['name_en']} dist={d:.6f} hub={s.get('hub_info','')}")

# Check M03 vs Sugitetsu
print("\n=== M03 vs Sugitetsu ===")
for ms in m_stations:
    if ms['code'] == 'M03':
        print(f"M03 {ms['name_en']} lat={ms['lat']:.10f} lon={ms['lon']:.10f}")
        for s in data['private'].get('Sugitetsu Main Line', {}).get('stations', []):
            d = distance(ms, s)
            if d < 0.005:
                print(f"  Sugitetsu {s['code']} {s['name_en']} dist={d:.6f} hub={s.get('hub_info','')}")

# Check M06 vs Matsubara Electric
print("\n=== M06 vs Matsubara Electric ===")
for ms in m_stations:
    if ms['code'] == 'M06':
        print(f"M06 {ms['name_en']} lat={ms['lat']:.10f} lon={ms['lon']:.10f}")
        for s in data['private'].get('Matsubara Electric Railway', {}).get('stations', []):
            d = distance(ms, s)
            if d < 0.005:
                print(f"  Matsubara Elec {s['code']} {s['name_en']} dist={d:.6f} hub={s.get('hub_info','')}")

# Check M16 vs Matsubara Senri
print("\n=== M16 vs Matsubara Senri ===")
for ms in m_stations:
    if ms['code'] == 'M16':
        print(f"M16 {ms['name_en']} lat={ms['lat']:.10f} lon={ms['lon']:.10f}")
        for s in data['private'].get('Matsubara Electric Railway Senri Line', {}).get('stations', []):
            d = distance(ms, s)
            if d < 0.005:
                print(f"  Matsubara Senri {s['code']} {s['name_en']} dist={d:.6f} hub={s.get('hub_info','')}")

# Check M17 vs Matsubara Senri
print("\n=== M17 vs Matsubara Senri ===")
for ms in m_stations:
    if ms['code'] == 'M17':
        print(f"M17 {ms['name_en']} lat={ms['lat']:.10f} lon={ms['lon']:.10f}")
        for s in data['private'].get('Matsubara Electric Railway Senri Line', {}).get('stations', []):
            d = distance(ms, s)
            if d < 0.005:
                print(f"  Matsubara Senri {s['code']} {s['name_en']} dist={d:.6f} hub={s.get('hub_info','')}")

# Check M19 vs Matsubara Senri
print("\n=== M19 vs Matsubara Senri ===")
for ms in m_stations:
    if ms['code'] == 'M19':
        print(f"M19 {ms['name_en']} lat={ms['lat']:.10f} lon={ms['lon']:.10f}")
        for s in data['private'].get('Matsubara Electric Railway Senri Line', {}).get('stations', []):
            d = distance(ms, s)
            if d < 0.005:
                print(f"  Matsubara Senri {s['code']} {s['name_en']} dist={d:.6f} hub={s.get('hub_info','')}")

# Check M20 vs Matsubara Senri
print("\n=== M20 vs Matsubara Senri ===")
for ms in m_stations:
    if ms['code'] == 'M20':
        print(f"M20 {ms['name_en']} lat={ms['lat']:.10f} lon={ms['lon']:.10f}")
        for s in data['private'].get('Matsubara Electric Railway Senri Line', {}).get('stations', []):
            d = distance(ms, s)
            if d < 0.005:
                print(f"  Matsubara Senri {s['code']} {s['name_en']} dist={d:.6f} hub={s.get('hub_info','')}")
