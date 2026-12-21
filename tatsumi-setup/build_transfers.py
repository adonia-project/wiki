import json, sys, math
sys.stdout.reconfigure(encoding='utf-8')

with open('all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Build a lookup of all metro stations by code
metro_stations = {}
for line_code in data['metro']:
    for s in data['metro'][line_code]:
        metro_stations[s['code']] = s

# M line stations
m_stations = data['metro']['M']

# 1. Find metro-to-metro transfers by coordinate matching
def distance(s1, s2):
    return math.sqrt((s1['lat'] - s2['lat'])**2 + (s1['lon'] - s2['lon'])**2)

# Build co-location map: M station code -> list of (other metro line code, station code, station name)
metro_colocations = {}
for ms in m_stations:
    for line_code in data['metro']:
        if line_code == 'M':
            continue
        for other_s in data['metro'][line_code]:
            d = distance(ms, other_s)
            if d < 0.001:  # very close = same station
                if ms['code'] not in metro_colocations:
                    metro_colocations[ms['code']] = []
                metro_colocations[ms['code']].append((line_code, other_s['code'], other_s['name_en']))

# 2. Find OR/private stations that reference M stations in hub_info
# Parse hub_info like "Metro: M19 Otemachi (M) 0.02km" or "Metro: M04 Hon-Sugisawa"
import re

# Build a map: M station code -> list of (section, line_name, station_name)
or_private_transfers = {}

# Also build a map: any metro station code -> M station code (for co-located stations)
# If an OR/private station references a non-M metro station that is co-located with an M station,
# then the OR/private line is also a transfer for the M station
metro_to_m = {}  # other metro code -> M station code
for m_code, colocations in metro_colocations.items():
    for (line_code, other_code, other_name) in colocations:
        metro_to_m[other_code] = m_code

# Now scan all OR and private stations
for section in ['or', 'private']:
    for line_name in data[section]:
        line_data = data[section][line_name]
        stations = line_data.get('stations', [])
        for s in stations:
            hub = s.get('hub_info', '')
            if not hub:
                continue
            # Parse hub_info for Metro references
            # Pattern: "Metro: XX## StationName" or "Metro: XX## StationName (X) X.XXkm"
            metro_matches = re.findall(r'Metro:\s+([A-Z]{1,2}\d+)\s', hub)
            for metro_ref in metro_matches:
                # Check if this references an M station directly
                if metro_ref.startswith('M'):
                    m_code = metro_ref
                    if m_code not in or_private_transfers:
                        or_private_transfers[m_code] = []
                    or_private_transfers[m_code].append((section, line_name, s['name_en']))
                # Check if this references a non-M metro station that is co-located with an M station
                elif metro_ref in metro_to_m:
                    m_code = metro_to_m[metro_ref]
                    if m_code not in or_private_transfers:
                        or_private_transfers[m_code] = []
                    or_private_transfers[m_code].append((section, line_name, s['name_en']))

            # Also check for Shinkansen references
            shinkansen_match = re.search(r'Shinkansen:\s*(.+?)(?:\s+\d|;|$)', hub)
            if shinkansen_match:
                # Check if this shinkansen station is co-located with an M station
                # We need to check if the OR/private station is at the same location as an M station
                for ms in m_stations:
                    d = distance(ms, s)
                    if d < 0.01:  # within ~1km
                        if ms['code'] not in or_private_transfers:
                            or_private_transfers[ms['code']] = []
                        or_private_transfers[ms['code']].append(('shinkansen', 'Harujima Shinkansen', s['name_en']))

# 3. Also check OR/private stations that are at the same coordinates as M stations
for section in ['or', 'private']:
    for line_name in data[section]:
        line_data = data[section][line_name]
        stations = line_data.get('stations', [])
        for s in stations:
            for ms in m_stations:
                d = distance(ms, s)
                if d < 0.002:  # very close
                    # Check if this OR/private station is already listed
                    already_listed = False
                    if ms['code'] in or_private_transfers:
                        for (sec, ln, sn) in or_private_transfers[ms['code']]:
                            if sec == section and ln == line_name:
                                already_listed = True
                                break
                    if not already_listed and s['name_en'] != ms['name_en'].replace(' (M)', ''):
                        # Check if names match closely
                        ms_name_clean = ms['name_en'].replace(' (M)', '')
                        if s['name_en'] == ms_name_clean or distance(ms, s) < 0.001:
                            if ms['code'] not in or_private_transfers:
                                or_private_transfers[ms['code']] = []
                            or_private_transfers[ms['code']].append((section, line_name, s['name_en']))

# Print the comprehensive transfer map
print("=== COMPREHENSIVE TRANSFER MAP FOR M LINE ===\n")
for ms in m_stations:
    code = ms['code']
    name = ms['name_en']
    print(f"\n{code} {name}:")
    
    # Metro transfers
    if code in metro_colocations:
        for (line_code, other_code, other_name) in metro_colocations[code]:
            print(f"  METRO: {line_code} ({other_code} {other_name})")
    
    # OR/Private transfers
    if code in or_private_transfers:
        for (section, line_name, station_name) in or_private_transfers[code]:
            print(f"  {section.upper()}: {line_name} (station: {station_name})")
