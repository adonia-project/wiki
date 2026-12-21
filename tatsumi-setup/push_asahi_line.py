import json
import re
import sys
import requests

sys.stdout.reconfigure(encoding='utf-8')

# ============================================================
# STEP 1: Load and parse the GIS data to find transfers
# ============================================================

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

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

# Find transfers for each Asahi Line station
transfers_map = {}  # station_code -> list of transfer strings

for asahi_station in asahi_stations:
    base_name = strip_suffix(asahi_station['name_en'])
    asahi_lat = asahi_station['lat']
    asahi_lon = asahi_station['lon']
    station_code = asahi_station['code']
    transfers = []
    seen_lines = set()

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
        if station_name == base_name:
            matched = True
        elif station.get('lat') is not None and station.get('lon') is not None:
            if coords_match(asahi_lat, asahi_lon, station['lat'], station['lon']):
                matched = True
        if matched:
            transfers.append(f"[[{line_name}]]")
            seen_lines.add(key)

    # Find private transfers by name or coordinates
    for line_name, station in private_stations:
        station_name = strip_suffix(station.get('name_en', ''))
        key = f"private_{line_name}"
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

    transfers_map[station_code] = transfers

# ============================================================
# STEP 2: Build the updated wiki article
# ============================================================

# Read the pre-edit wiki content
with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\wiki_pre_edit\Asahi_Line.mediawiki', 'r', encoding='utf-8') as f:
    wiki_content = f.read()

# --- A. Update infobox ---
# Change | name = {{OMSN|A|00}} Asahi Line to logo + plain name
wiki_content = wiki_content.replace(
    "| name = {{OMSN|A|00}} Asahi Line",
    "| logo = Okami Metro Asahi line symbol.svg\n| logosize = 50px\n| name = Asahi Line"
)

# --- B. Update table header ---
wiki_content = wiki_content.replace(
    "! # !! Station !! Sanese !! Ward !! Interchange",
    "! # !! Station !! Sanese !! Location !! Interchange"
)

# --- C & D & E. Update station table rows ---
# For each Asahi Line station, update the table row:
# - Strip (A) suffix from station name
# - Change Ward to "Ward, Okami" format
# - Update transfers
# - Remove coordinates (none in existing table)

for asahi_station in asahi_stations:
    station_code = asahi_station['code']
    station_num_omsn = asahi_station['code']  # e.g., "A01"
    # Format OMSN: {{OMSN|A|01}}
    omsn_code = f"{{{{OMSN|A|{station_code[1:]}}}}}"
    
    # Original name with (A) suffix
    orig_name = asahi_station['name_en']
    # Stripped name
    clean_name = strip_suffix(orig_name)
    # Sanese name
    sanese = asahi_station['name_jp']
    # Ward
    ward = asahi_station['ward']
    # Location: "Ward, Okami"
    if ward:
        location = f"{ward}, Okami"
    else:
        location = "Okami"
    
    # Transfers
    transfers = transfers_map.get(station_code, [])
    transfer_str = "<br>".join(transfers) if transfers else ""
    
    # Build the new row
    new_row = f"| {omsn_code} || {clean_name} || {sanese} || {location} || {transfer_str}"
    
    # Find and replace the old row
    # The old rows have patterns like:
    # | {{OMSN|A|01}} || Hozumi-Oiwake (A) || 穂積追分 || Aoi || ...
    
    # Build a regex to find the old row
    # The old row starts with | {{OMSN|A|XX}} and ends at the next |- or |}
    station_num_str = station_code[1:]  # e.g., "01"
    
    # Escape special regex characters in the original name
    orig_name_escaped = re.escape(orig_name)
    sanese_escaped = re.escape(sanese)
    
    # Pattern to match the old row
    # The old row format: | {{OMSN|A|XX}} || StationName || Sanese || Ward || Transfers
    # But the transfers part might contain various characters
    
    # Let's use a more targeted approach: find the line that starts with the OMSN code
    # and replace the entire line content
    
    old_omsn = f"{{{{OMSN|A|{station_num_str}}}}}"
    
    # Find the line containing this OMSN code in the table
    lines = wiki_content.split('\n')
    for i, line in enumerate(lines):
        if old_omsn in line and line.strip().startswith('|'):
            # This is a table row - replace it
            lines[i] = new_row
            break
    
    wiki_content = '\n'.join(lines)

# ============================================================
# STEP 2.5: Verify the updated table
# ============================================================

# Print the updated table section for verification
print("\n=== Updated Table Section ===")
# Find the table in the wiki content
table_start = wiki_content.find('{| class="wikitable sortable"')
table_end = wiki_content.find('|}', table_start)
if table_start >= 0 and table_end >= 0:
    print(wiki_content[table_start:table_end+2])

# Print the updated infobox for verification
print("\n=== Updated Infobox ===")
infobox_start = wiki_content.find('{{Infobox rail line')
infobox_end = wiki_content.find('}}', infobox_start)
if infobox_start >= 0 and infobox_end >= 0:
    print(wiki_content[infobox_start:infobox_end+2])

print("\n=== Verification complete. Proceeding to push... ===\n")

# ============================================================
# STEP 3: Push to TALOD Miraheze wiki
# ============================================================

# Load credentials
with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

wiki_config = config['wiki']
api_url = wiki_config['url']
username = wiki_config['bot_username']
password = wiki_config['bot_password']

# Create session
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/1.0 (Letta Code)'})

# Step 1: Get login token
print("Getting login token...")
resp = session.get(api_url, params={
    'action': 'query',
    'meta': 'tokens',
    'type': 'login',
    'format': 'json'
})
login_token = resp.json()['query']['tokens']['logintoken']
print(f"  Login token obtained.")

# Step 2: Login
print("Logging in...")
login_resp = session.post(api_url, data={
    'action': 'login',
    'lgname': username,
    'lgpassword': password,
    'lgtoken': login_token,
    'format': 'json'
})
login_result = login_resp.json()
if login_result.get('login', {}).get('result') == 'Success':
    print("  Login successful.")
else:
    print(f"  Login failed: {login_result}")
    sys.exit(1)

# Step 3: Get CSRF token
print("Getting CSRF token...")
resp = session.get(api_url, params={
    'action': 'query',
    'meta': 'tokens',
    'format': 'json'
})
csrf_token = resp.json()['query']['tokens']['csrftoken']
print(f"  CSRF token obtained.")

# Step 4: Edit the page
print("Pushing article to wiki...")
edit_resp = session.post(api_url, data={
    'action': 'edit',
    'title': 'Asahi Line',
    'text': wiki_content,
    'summary': 'Updated infobox format, table format, transfers',
    'token': csrf_token,
    'format': 'json'
})
edit_result = edit_resp.json()
if edit_result.get('edit', {}).get('result') == 'Success':
    print(f"  Article pushed successfully! Page ID: {edit_result['edit'].get('pageid')}")
else:
    print(f"  Edit failed: {edit_result}")

print("\nDone!")
