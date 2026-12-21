import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Find all stations with "Airport" in the name across all systems
print("=== AIRPORT STATIONS ACROSS ALL SYSTEMS ===\n")

# Metro
print("--- METRO ---")
for line_code, stations in data['metro'].items():
    for s in stations:
        if 'airport' in s.get('name_en', '').lower() or 'Airport' in s.get('name_en', ''):
            print(f"  {line_code} {s['code']}: {s['name_en']} ({s.get('name_jp', '')}) — seq {s['sequence']}, ward: {s.get('ward', 'N/A')}")

# OR
print("\n--- OR ---")
for line_name, line_data in data['or'].items():
    for s in line_data['stations']:
        if 'airport' in s.get('name_en', '').lower() or 'Airport' in s.get('name_en', ''):
            print(f"  {line_name} {s['code']}: {s['name_en']} ({s.get('name_jp', '')}) — seq {s.get('sequence', 'N/A')}, municipality: {s.get('municipality', 'N/A')}")
            if s.get('hub_info'):
                print(f"    hub_info: {s['hub_info']}")

# Private
print("\n--- PRIVATE ---")
for line_name, line_data in data['private'].items():
    for s in line_data['stations']:
        if 'airport' in s.get('name_en', '').lower() or 'Airport' in s.get('name_en', ''):
            print(f"  {line_name} {s['code']}: {s['name_en']} ({s.get('name_jp', '')}) — seq {s.get('sequence', 'N/A')}, municipality: {s.get('municipality', 'N/A')}")
            if s.get('hub_info'):
                print(f"    hub_info: {s['hub_info']}")

# Also look for lines with "Airport" in the line name
print("\n=== LINES WITH 'AIRPORT' IN NAME ===\n")
for line_name, line_data in data['or'].items():
    if 'airport' in line_name.lower():
        print(f"  OR: {line_name} (code: {line_data.get('code', 'N/A')}) — {len(line_data['stations'])} stations")
        for s in line_data['stations'][:5]:
            print(f"    {s['code']}: {s['name_en']} ({s.get('name_jp', '')})")
        if len(line_data['stations']) > 5:
            print(f"    ... and {len(line_data['stations']) - 5} more")

for line_name, line_data in data['private'].items():
    if 'airport' in line_name.lower():
        print(f"  Private: {line_name} (code: {line_data.get('code', 'N/A')}) — {len(line_data['stations'])} stations")
        for s in line_data['stations'][:5]:
            print(f"    {s['code']}: {s['name_en']} ({s.get('name_jp', '')})")
        if len(line_data['stations']) > 5:
            print(f"    ... and {len(line_data['stations']) - 5} more")

# Also check for "Express" or "Tobu" in line names
print("\n=== LINES WITH 'EXPRESS' OR 'TOBU' IN NAME ===\n")
for line_name, line_data in data['or'].items():
    if 'express' in line_name.lower() or 'tobu' in line_name.lower():
        print(f"  OR: {line_name} — {len(line_data['stations'])} stations")
for line_name, line_data in data['private'].items():
    if 'express' in line_name.lower() or 'tobu' in line_name.lower():
        print(f"  Private: {line_name} — {len(line_data['stations'])} stations")
        for s in line_data['stations']:
            print(f"    {s['code']}: {s['name_en']} ({s.get('name_jp', '')})")

# OR Okami-Tobu Line (Z) — check if it connects to Tobu Airport
print("\n=== OR OKAMI-TOBU LINE (Z) ===")
z_line = data['or'].get('OR Okami-Tobu Line', {})
print(f"  {len(z_line.get('stations', []))} stations")
for s in z_line.get('stations', []):
    print(f"  {s['code']}: {s['name_en']} ({s.get('name_jp', '')})")
    if s.get('hub_info'):
        print(f"    hub_info: {s['hub_info']}")

# Metro I line (Imaichi) — connects to Okami-Tobu Airport
print("\n=== METRO IMAICHI LINE (I) — AIRPORT STATIONS ===")
i_line = data['metro'].get('I', [])
for s in i_line:
    if 'airport' in s.get('name_en', '').lower() or 'tobu' in s.get('name_en', '').lower():
        print(f"  {s['code']}: {s['name_en']} ({s.get('name_jp', '')}) — seq {s['sequence']}")

# Tokuden Airport Express (TX)
print("\n=== TOKUDEN AIRPORT EXPRESS (TX) ===")
tx_line = data['private'].get('Tokuden Airport Express Line', {})
print(f"  {len(tx_line.get('stations', []))} stations")
for s in tx_line.get('stations', []):
    print(f"  {s['code']}: {s['name_en']} ({s.get('name_jp', '')})")
    if s.get('hub_info'):
        print(f"    hub_info: {s['hub_info']}")
