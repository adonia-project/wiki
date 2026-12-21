import json
import re
import sys
sys.stdout.reconfigure(encoding='utf-8')

# Load the JSON data
with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Print top-level keys
print("Top-level keys:", list(data.keys()))
print()

# Print OR line names
if 'or' in data:
    print("OR lines:")
    for line_name in data['or']:
        print(f"  {line_name} (code: {data['or'][line_name].get('code', 'N/A')})")
    print()

# Print private line names
if 'private' in data:
    print("Private lines:")
    for line_name in data['private']:
        print(f"  {line_name} (code: {data['private'][line_name].get('code', 'N/A')})")
    print()

# Print shinkansen line names
if 'shinkansen' in data:
    print("Shinkansen lines:")
    for line_name in data['shinkansen']:
        print(f"  {line_name}")
    print()

# Metro line name mapping
metro_line_names = {
    'A': 'Asahi Line',
    'B': 'Nanboku Line (Okami)',
    'C': 'Chūō Line (Okami)',
    'D': 'Tedorigawa Line',
    'G': 'Tokushige Line',
    'H': 'Hitotsubashi Line',
    'I': 'Imaichi Line',
    'K': 'Tokuyama Line (Okami Metro)',
    'M': 'Miyoshi Line',
    'N': 'Nagata Line',
    'P': 'Port Town Line',
    'S': 'Shitayanagi Line',
    'T': 'Tozai Line (Okami)',
}

metro_display_names = {
    'A': 'Asahi Line',
    'B': 'Nanboku Line',
    'C': 'Chūō Line',
    'D': 'Tedorigawa Line',
    'G': 'Tokushige Line',
    'H': 'Hitotsubashi Line',
    'I': 'Imaichi Line',
    'K': 'Tokuyama Line',
    'M': 'Miyoshi Line',
    'N': 'Nagata Line',
    'P': 'Port Town Line',
    'S': 'Shitayanagi Line',
    'T': 'Tozai Line',
}

def strip_suffix(name):
    """Remove (X) suffix from station name"""
    if name is None:
        return ""
    return re.sub(r'\s*\([A-Z]+\)\s*$', '', name)

def coords_match(lat1, lon1, lat2, lon2, threshold=0.003):
    """Check if two coordinates are within threshold"""
    return abs(lat1 - lat2) < threshold and abs(lon1 - lon2) < threshold

# Get Asahi Line stations
asahi_stations = data['metro']['A']

# Build index of all stations
metro_index = {}  # base_name -> list of (line_code, station_num, station)
or_stations = []  # list of (line_name, station)
private_stations = []  # list of (line_name, station)
shinkansen_stations = []  # list of (line_name, station)

# Process metro stations (excluding Asahi Line)
for line_code, stations in data['metro'].items():
    if line_code == 'A':
        continue
    for station in stations:
        base_name = strip_suffix(station['name_en'])
        station_num = int(station['code'][1:])
        if base_name not in metro_index:
            metro_index[base_name] = []
        metro_index[base_name].append((line_code, station_num, station))

# Process OR stations
if 'or' in data:
    for line_name, line_data in data['or'].items():
        for station in line_data.get('stations', []):
            or_stations.append((line_name, station))

# Process private stations
if 'private' in data:
    for line_name, line_data in data['private'].items():
        for station in line_data.get('stations', []):
            private_stations.append((line_name, station))

# Process shinkansen stations
if 'shinkansen' in data:
    for line_name, line_data in data['shinkansen'].items():
        for station in line_data.get('stations', []):
            shinkansen_stations.append((line_name, station))

# Find transfers for each Asahi Line station
print("=== Asahi Line Transfers ===")
for asahi_station in asahi_stations:
    base_name = strip_suffix(asahi_station['name_en'])
    asahi_lat = asahi_station['lat']
    asahi_lon = asahi_station['lon']
    transfers = []
    seen_lines = set()  # To deduplicate
    
    # Find metro transfers by name
    if base_name in metro_index:
        for line_code, station_num, station in metro_index[base_name]:
            key = f"metro_{line_code}"
            if key not in seen_lines:
                title = metro_line_names.get(line_code, line_code)
                display = metro_display_names.get(line_code, line_code)
                if title != display:
                    transfers.append(f"{{{{OMSN|{line_code}|{station_num:02d}}}}} [[{title}|{display}]]")
                else:
                    transfers.append(f"{{{{OMSN|{line_code}|{station_num:02d}}}}} [[{title}]]")
                seen_lines.add(key)
    
    # Find OR transfers by name or coordinates
    for line_name, station in or_stations:
        station_name = strip_suffix(station.get('name_en', ''))
        key = f"or_{line_name}"
        if key in seen_lines:
            continue
        matched = False
        match_type = ""
        if station_name == base_name:
            matched = True
            match_type = "name"
        elif station.get('lat') is not None and station.get('lon') is not None:
            if coords_match(asahi_lat, asahi_lon, station['lat'], station['lon']):
                matched = True
                match_type = f"coords (dist={abs(asahi_lat-station['lat']):.6f}, {abs(asahi_lon-station['lon']):.6f})"
        if matched:
            transfers.append(f"[[{line_name}]]")
            seen_lines.add(key)
            print(f"    OR match: {line_name} - {station.get('name_en', '?')} by {match_type}")
    
    # Find private transfers by name or coordinates
    for line_name, station in private_stations:
        station_name = strip_suffix(station.get('name_en', ''))
        key = f"private_{line_name}"
        if key in seen_lines:
            continue
        matched = False
        match_type = ""
        if station_name == base_name:
            matched = True
            match_type = "name"
        elif station.get('lat') is not None and station.get('lon') is not None:
            if coords_match(asahi_lat, asahi_lon, station['lat'], station['lon']):
                matched = True
                match_type = f"coords (dist={abs(asahi_lat-station['lat']):.6f}, {abs(asahi_lon-station['lon']):.6f})"
        if matched:
            transfers.append(f"[[{line_name}]]")
            seen_lines.add(key)
            print(f"    Private match: {line_name} - {station.get('name_en', '?')} by {match_type}")
    
    # Find shinkansen transfers by name or coordinates
    for line_name, station in shinkansen_stations:
        station_name = strip_suffix(station.get('name_en', ''))
        key = f"shinkansen_{line_name}"
        if key in seen_lines:
            continue
        matched = False
        if station_name == base_name:
            matched = True
        elif station.get('lat') is not None and station.get('lon') is not None:
            if coords_match(asahi_lat, asahi_lon, station['lat'], station['lon']):
                matched = True
        if matched:
            transfers.append(f"[[{line_name}]]")
            seen_lines.add(key)
    
    transfer_str = "<br>".join(transfers) if transfers else ""
    print(f"{asahi_station['code']}: {base_name} ({asahi_station['ward']}) -> {transfer_str}")
