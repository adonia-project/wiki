import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open('all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# 1. Check if any metro station has hub_info
print("=== Metro stations with hub_info ===")
for line_code in data['metro']:
    for s in data['metro'][line_code]:
        if s.get('hub_info'):
            print(f"  {line_code}/{s['code']} {s['name_en']} hub_info={s['hub_info']}")

# 2. Find OR/private stations that reference M line stations in hub_info
print("\n=== OR/Private stations referencing M line in hub_info ===")
for section in ['or', 'private']:
    for line_name in data[section]:
        line_data = data[section][line_name]
        stations = line_data.get('stations', []) if isinstance(line_data, dict) else []
        for s in stations:
            hub = s.get('hub_info', '')
            if hub and 'M' in hub:
                # Check if it references an M station
                # hub_info format like "Metro: M19 Otemachi (M)" or "Metro: B15 Otemachi (B) 0.01km"
                pass  # We'll check more carefully below

# 3. Better approach: Find all OR/private stations with hub_info containing metro references
# Then match them to M stations by name or coordinates
print("\n=== All OR/Private stations with hub_info (non-null) ===")
for section in ['or', 'private']:
    for line_name in data[section]:
        line_data = data[section][line_name]
        stations = line_data.get('stations', []) if isinstance(line_data, dict) else []
        for s in stations:
            hub = s.get('hub_info', '')
            if hub:
                print(f"  [{section}] {line_name} | {s.get('code','')} {s['name_en']} | hub_info={hub}")

# 4. Find metro stations from other lines with same coordinates as M stations
print("\n=== Metro transfers by coordinate matching ===")
m_stations = data['metro']['M']
for line_code in data['metro']:
    if line_code == 'M':
        continue
    for s in data['metro'][line_code]:
        for m_s in m_stations:
            if abs(s['lat'] - m_s['lat']) < 0.001 and abs(s['lon'] - m_s['lon']) < 0.001:
                print(f"  M{m_s['sequence']:02d} {m_s['name_en']} <-> {line_code}{s['sequence']:02d} {s['name_en']}")
