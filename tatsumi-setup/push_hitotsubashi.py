#!/usr/bin/env python3
"""
Push updated Hitotsubashi Line article to TALOD Miraheze wiki.
"""

import json
import re
import requests
import sys
sys.stdout.reconfigure(encoding='utf-8')

# --- Load credentials ---
with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

wiki_url = config['wiki']['url']
bot_username = config['wiki']['bot_username']
bot_password = config['wiki']['bot_password']

# --- Load GIS data ---
with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    gis_data = json.load(f)

# --- Load pre-edit wiki article ---
with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\wiki_pre_edit\Hitotsubashi_Line.mediawiki', 'r', encoding='utf-8') as f:
    wiki_content = f.read()

# --- Build transfer data from GIS ---

# Metro line wiki title mapping
metro_wiki_titles = {
    'A': 'Asahi Line',
    'B': 'Nanboku Line (Okami)',
    'C': 'Chūō Line (Okami)',
    'D': 'Tedorigawa Line',
    'G': 'Tokushige Line',
    'H': 'Hitotsubashi Line',
    'I': 'Imaichi Line',
    'K': 'Tokuyama Line',
    'M': 'Miyoshi Line',
    'N': 'Nagata Line',
    'P': 'Nankō Port Town Line',
    'S': 'Shitayanagi Line',
    'T': 'Tozai Line (Okami)',
}

# OR line wiki title mapping
or_wiki_titles = {
    'O': 'OR Main Line',
    'L': 'OR Okami Loop Line',
    'F': 'OR Fukushima Line',
    'W': 'OR Iwashi Line',
    'Y': 'OR Iyo Line',
    'Q': 'OR Okazaki Line',
    'J': 'OR Yamagata Line',
    'E': 'OR Ishite Line',
    'U': 'OR Kurose Line',
    'V': 'OR Minato Line',
    'R': 'OR Nishi-Harujima Main Line',
    'X': 'OR Nishi-Harujima Main Line (Fukushima - Shinagawa)',
    'Z': 'OR Okami-Tobu Line',
    'B': 'OR Raisakura Line',
    'D': 'OR Hazu Line',
}

# Private line wiki title mapping
private_wiki_titles = {
    'AK': 'Akitetsu Akita Line',
    'AN': 'Akitetsu Naraha Line',
    'AY': 'Akitetsu Yunohara Line',
    'FK': 'Fukukyu Fukushima Line',
    'FT': 'Fukukyu Tomioka Line',
    'OT': 'Okaden Toyohama Line',
    'OO': 'Okaden Okazaki Line',
    'SM': 'Sanshi Main Line',
    'TM': 'Tokuden Main Line',
    'TK': 'Toukai Main Line',
    'YM': 'Yometsu Main Line',
    'ME': 'Matsubara Electric',
    'MS': 'Matsubara Senri Line',
    'SG': 'Sugitetsu Main Line',
    'SK': 'Sanshi Mikame Line',
    'TX': 'Tokuden Airport Express Line',
    'TS': 'Tokuden Sakae Line',
    'YH': 'Yometetsu Hijikawa Line',
}

# Build H station lookup by clean name
h_stations = gis_data['metro']['H']
h_names = {}
for s in h_stations:
    name = s['name_en']
    clean_name = re.sub(r'\s*\(H\)\s*$', '', name)
    h_names[clean_name.lower()] = s['code']

# Build transfer map for each H station
# Key: H station code, Value: list of transfer strings
transfers = {}

# 1. Metro cross-platform transfers (same station name)
for line_code, stations in gis_data.get('metro', {}).items():
    if line_code == 'H':
        continue
    for s in stations:
        s_name = s.get('name_en', '')
        clean = re.sub(r'\s*\([A-Z]\)\s*$', '', s_name)
        if clean.lower() in h_names:
            h_code = h_names[clean.lower()]
            if h_code not in transfers:
                transfers[h_code] = []
            # Format: {{OMSN|X|NN}} [[Line Name]]
            station_num = s['code'][1:]  # Remove line letter prefix
            wiki_title = metro_wiki_titles.get(line_code, f'{line_code} Line')
            transfer_str = f'{{{{OMSN|{line_code}|{station_num}}}}} [[{wiki_title}]]'
            transfers[h_code].append(transfer_str)

# 2. OR transfers (same station name)
for line_name, line_data in gis_data.get('or', {}).items():
    line_code = line_data.get('code', '')
    stations = line_data.get('stations', [])
    for s in stations:
        s_name = s.get('name_en', '')
        clean = re.sub(r'\s*\([A-Z]\)\s*$', '', s_name)
        if clean.lower() in h_names:
            h_code = h_names[clean.lower()]
            if h_code not in transfers:
                transfers[h_code] = []
            wiki_title = or_wiki_titles.get(line_code, line_name)
            if wiki_title:
                transfer_str = f'[[{wiki_title}]]'
                if transfer_str not in transfers[h_code]:
                    transfers[h_code].append(transfer_str)

# 3. Private transfers (same station name)
for line_name, line_data in gis_data.get('private', {}).items():
    line_code = line_data.get('code', '')
    stations = line_data.get('stations', [])
    for s in stations:
        s_name = s.get('name_en', '')
        clean = re.sub(r'\s*\([A-Z]\)\s*$', '', s_name)
        if clean.lower() in h_names:
            h_code = h_names[clean.lower()]
            if h_code not in transfers:
                transfers[h_code] = []
            wiki_title = private_wiki_titles.get(line_code, line_name)
            if wiki_title:
                transfer_str = f'[[{wiki_title}]]'
                if transfer_str not in transfers[h_code]:
                    transfers[h_code].append(transfer_str)

# 4. Hub_info transfers (OR stations with hub_info referencing H stations, no name match)
# OR Okami Loop Line L04 National Stadium -> H21 Beni
# Check all OR lines for hub_info referencing H stations where the OR station name
# does NOT match any H station name (to avoid duplicates with name-match transfers)
for line_name, line_data in gis_data.get('or', {}).items():
    line_code = line_data.get('code', '')
    stations = line_data.get('stations', [])
    for s in stations:
        hub = s.get('hub_info', '')
        if hub:
            # Find H## references in hub_info
            h_matches = re.findall(r'H(\d{2})', hub)
            for m in h_matches:
                h_code = 'H' + m
                # Check if this OR station name matches any H station name
                s_name = s.get('name_en', '')
                clean = re.sub(r'\s*\([A-Z]\)\s*$', '', s_name)
                # Only add if the OR station name does NOT match any H station name
                # (name-match transfers are already handled above)
                if clean.lower() not in h_names:
                    if h_code not in transfers:
                        transfers[h_code] = []
                    wiki_title = or_wiki_titles.get(line_code, line_name)
                    if wiki_title:
                        transfer_str = f'[[{wiki_title}]]'
                        if transfer_str not in transfers[h_code]:
                            transfers[h_code].append(transfer_str)

# Also check private lines for hub_info referencing H stations
for line_name, line_data in gis_data.get('private', {}).items():
    line_code = line_data.get('code', '')
    stations = line_data.get('stations', [])
    for s in stations:
        hub = s.get('hub_info', '')
        if hub:
            h_matches = re.findall(r'H(\d{2})', hub)
            for m in h_matches:
                h_code = 'H' + m
                s_name = s.get('name_en', '')
                clean = re.sub(r'\s*\([A-Z]\)\s*$', '', s_name)
                # Only add if the private station name does NOT match any H station name
                if clean.lower() not in h_names:
                    if h_code not in transfers:
                        transfers[h_code] = []
                    wiki_title = private_wiki_titles.get(line_code, line_name)
                    if wiki_title:
                        transfer_str = f'[[{wiki_title}]]'
                        if transfer_str not in transfers[h_code]:
                            transfers[h_code].append(transfer_str)

# Print transfer summary for verification
print("=== Transfer Summary ===")
for h_station in h_stations:
    code = h_station['code']
    name = re.sub(r'\s*\(H\)\s*$', '', h_station['name_en'])
    t = transfers.get(code, [])
    if t:
        print(f"{code} {name}: {'; '.join(t)}")
    else:
        print(f"{code} {name}: (none)")

print()
print("=== Building updated article ===")

# --- Build updated wiki content ---

# A. Infobox changes
# Replace the name line and add logo fields
old_infobox_name = '| name = {{OMSN|H|00}} Hitotsubashi Line'
new_infobox_name = '| logo = Okami Metro Hitotsubashi line symbol.svg\n| logosize = 50px\n| name = Hitotsubashi Line'
wiki_content = wiki_content.replace(old_infobox_name, new_infobox_name)

# B. Table header change
old_header = '! # !! Station !! Sanese !! Ward !! Interchange'
new_header = '! # !! Station !! Sanese !! Location !! Interchange'
wiki_content = wiki_content.replace(old_header, new_header)

# C & D & E. Update station table rows
# Build new table rows from GIS data, preserving wiki station names but stripping (H) tags

# Parse existing wiki table to get station names and sanese
# The existing table has rows like:
# | {{OMSN|H|01}} || Kifune || 貴船 || Hojo || 
# We need to:
# 1. Strip (H) from station names
# 2. Change Ward to Location format (Ward-ku, Okami)
# 3. Update transfers
# 4. Remove coordinates (none present in existing table)

# Build a mapping of H station code -> wiki station name and sanese from existing table
wiki_station_info = {}
table_pattern = re.compile(
    r'\|\s*\{\{OMSN\|H\|(\d+)\}\}\s*\|\|\s*(.*?)\s*\|\|\s*(.*?)\s*\|\|\s*(.*?)\s*\|\|\s*(.*?)\s*(?:\r?\n\|\-|\r?\n\|\})',
    re.DOTALL
)

# Actually, let's parse more carefully
lines = wiki_content.split('\n')
in_table = False
current_h_code = None
for i, line in enumerate(lines):
    if '{| class="wikitable' in line:
        in_table = True
        continue
    if in_table and line.strip() == '|}':
        in_table = False
        continue
    if in_table and '{{OMSN|H|' in line:
        # Parse the row
        match = re.search(r'\{\{OMSN\|H\|(\d+)\}\}\s*\|\|\s*(.*?)\s*\|\|\s*(.*?)\s*\|\|\s*(.*?)\s*\|\|\s*(.*)', line)
        if match:
            seq = match.group(1)
            station_name = match.group(2).strip()
            sanese = match.group(3).strip()
            ward = match.group(4).strip()
            old_transfer = match.group(5).strip()
            wiki_station_info[seq] = {
                'station_name': station_name,
                'sanese': sanese,
                'ward': ward,
                'old_transfer': old_transfer,
            }

print("Parsed wiki station info:")
for seq, info in sorted(wiki_station_info.items()):
    print(f"  H{seq}: {info['station_name']} | {info['sanese']} | {info['ward']} | {info['old_transfer']}")

# Now rebuild the table
# Build new table rows
new_table_rows = []

# Get the H stations in order
for h_station in h_stations:
    code = h_station['code']
    seq_num = code[1:]  # Remove 'H' prefix
    seq_str = seq_num.lstrip('0') if len(seq_num) > 1 and seq_num[0] == '0' else seq_num
    # Actually, keep the zero-padded number for OMSN
    omsn_num = seq_num  # e.g., "01", "02", etc.
    
    # Get wiki station name (preserve existing, strip (H))
    if omsn_num in wiki_station_info:
        station_name = wiki_station_info[omsn_num]['station_name']
        sanese = wiki_station_info[omsn_num]['sanese']
    else:
        # Fallback to GIS data
        station_name = h_station['name_en']
        sanese = h_station['name_jp']
    
    # Strip (H) from station name
    station_name = re.sub(r'\s*\(H\)\s*$', '', station_name)
    
    # Build location string
    ward = h_station.get('ward', '')
    if ward:
        location = f'{ward}-ku, Okami'
    else:
        location = 'Okami'
    
    # Build transfer string
    t = transfers.get(code, [])
    transfer_str = '<br>'.join(t) if t else ''
    
    # Build row
    row = f'| {{{{OMSN|H|{omsn_num}}}}} || {station_name} || {sanese} || {location} || {transfer_str}'
    new_table_rows.append(row)

# Now replace the table in the wiki content
# Find the table start and end
table_start_idx = None
table_end_idx = None
for i, line in enumerate(lines):
    if '{| class="wikitable' in line:
        table_start_idx = i
    if table_start_idx is not None and line.strip() == '|}' and i > table_start_idx:
        table_end_idx = i
        break

print(f"\nTable found at lines {table_start_idx} to {table_end_idx}")

# Build new table
new_table_lines = []
new_table_lines.append('{| class="wikitable sortable" style="margin:auto; text-align:center;"')
new_table_lines.append('! # !! Station !! Sanese !! Location !! Interchange')
for row in new_table_rows:
    new_table_lines.append('|-')
    new_table_lines.append(row)
new_table_lines.append('|}')

# Replace old table with new table
new_lines = lines[:table_start_idx] + new_table_lines + lines[table_end_idx + 1:]
new_wiki_content = '\n'.join(new_lines)

# Fix line endings - the original uses \r\n
# Actually, let's check what the original uses
# The Read output shows \r\n, so let's preserve that
# But we split on \n, so we need to rejoin with \r\n if original used \r\n
if '\r\n' in wiki_content:
    new_wiki_content = new_wiki_content.replace('\n', '\r\n')

print("\n=== Updated article preview (first 2000 chars) ===")
print(new_wiki_content[:2000])

# --- Push to wiki ---
print("\n=== Pushing to wiki ===")

# Login
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/1.0 (Letta Code)'})

# Get login token
login_token_params = {
    'action': 'query',
    'meta': 'tokens',
    'type': 'login',
    'format': 'json'
}
resp = session.get(wiki_url, params=login_token_params)
login_token = resp.json()['query']['tokens']['logintoken']
print(f"Got login token")

# Login
login_params = {
    'action': 'login',
    'lgname': bot_username,
    'lgpassword': bot_password,
    'lgtoken': login_token,
    'format': 'json'
}
resp = session.post(wiki_url, data=login_params)
login_result = resp.json()
print(f"Login result: {login_result.get('login', {}).get('result', 'UNKNOWN')}")

if login_result.get('login', {}).get('result') != 'Success':
    print("Login failed!")
    print(json.dumps(login_result, indent=2))
    sys.exit(1)

# Get edit token
edit_token_params = {
    'action': 'query',
    'meta': 'tokens',
    'format': 'json'
}
resp = session.get(wiki_url, params=edit_token_params)
edit_token = resp.json()['query']['tokens']['csrftoken']
print(f"Got edit token")

# Edit the page
edit_params = {
    'action': 'edit',
    'title': 'Hitotsubashi Line',
    'text': new_wiki_content,
    'summary': 'Updated infobox format, table format, transfers',
    'token': edit_token,
    'format': 'json'
}
resp = session.post(wiki_url, data=edit_params)
edit_result = resp.json()
print(f"Edit result: {edit_result.get('edit', {}).get('result', 'UNKNOWN')}")

if edit_result.get('edit', {}).get('result') == 'Success':
    print(f"Successfully updated 'Hitotsubashi Line' on TALOD wiki!")
    print(f"Page ID: {edit_result.get('edit', {}).get('pageid', 'N/A')}")
else:
    print("Edit failed!")
    print(json.dumps(edit_result, indent=2))
    sys.exit(1)
