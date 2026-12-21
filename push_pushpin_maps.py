"""Add pushpin_map=Okaiken and lat/long coordinates to city infoboxes.

For each city, fetches the current page content, modifies the Infobox settlement
template to add pushpin map parameters, and pushes the updated content.

Coordinates source: List of municipalities in Okaiken (2026 Geography Database)
"""
import requests, json, sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# ── City data ──────────────────────────────────────────────────────────────
# Format: wiki_title → (lat_decimal, lon_decimal, notes)
CITIES = {
    "Shinagawa":       (16.52192, 156.49518,  "Miyagi Prefecture"),
    "Okami":            (16.74095, 158.24047,  "Okami Metropolis"),
    "Minatojima":       (19.31111, 164.13194,  "Seto Prefecture"),
    "Mito":             (20.85327, 164.42267,  "Mito Prefecture"),
    "Toyozawa":         (20.49836, 164.25098,  "Toyozawa Metropolis"),
    "Aizawa":           (14.01764, 162.53957,  "Aizawa Prefecture"),
    "Hinomae":          (26.5,     168.0,      "Aomori Prefecture (estimated)"),
}

def decimal_to_dms(lat, lon):
    """Convert decimal degrees to DMS components for Infobox settlement."""
    lat_abs = abs(lat)
    lon_abs = abs(lon)
    latd = int(lat_abs)
    latm = int((lat_abs - latd) * 60)
    lats = round(((lat_abs - latd) * 60 - latm) * 60)
    if lats == 60:
        lats = 0
        latm += 1
    if latm == 60:
        latm = 0
        latd += 1
    longd = int(lon_abs)
    longm = int((lon_abs - longd) * 60)
    longs = round(((lon_abs - longd) * 60 - longm) * 60)
    if longs == 60:
        longs = 0
        longm += 1
    if longm == 60:
        longm = 0
        longd += 1
    latNS = "S" if lat < 0 else "N"
    longEW = "E" if lon >= 0 else "W"
    return {
        'latd': latd, 'latm': latm, 'lats': lats, 'latNS': latNS,
        'longd': longd, 'longm': longm, 'longs': longs, 'longEW': longEW,
    }


def add_pushpin_to_infobox(content, dms, city_name):
    """Add pushpin_map=Okaiken and lat/long params to Infobox settlement.
    
    Strategy: Find the Infobox settlement template and ensure all required
    pushpin parameters are present. If they exist but are empty, fill them in.
    If they don't exist, add them after the map_caption line.
    """
    # Check if the page has an Infobox settlement
    if '{{Infobox settlement' not in content:
        print(f"  WARNING: No Infobox settlement found for {city_name}")
        return content
    
    # Build the pushpin parameters
    pushpin_params = f"""| pushpin_map = Okaiken
| pushpin_label_position = 
| pushpin_map_alt = 
| pushpin_map_caption = Location in Okaiken
| latd = {dms['latd']}
| latm = {dms['latm']}
| lats = {dms['lats']}
| latNS = {dms['latNS']}
| longd = {dms['longd']}
| longm = {dms['longm']}
| longs = {dms['longs']}
| longEW = {dms['longEW']}"""

    # Strategy 1: If pushpin_map already exists (even if empty), replace the block
    # Find the pushpin_map line and replace the entire pushpin block
    pushpin_pattern = re.compile(
        r'\| pushpin_map\s*=\s*[^\n]*\n'
        r'(?:\| pushpin_label_position\s*=\s*[^\n]*\n)?'
        r'(?:\| pushpin_map_alt\s*=\s*[^\n]*\n)?'
        r'(?:\| pushpin_map_caption\s*=\s*[^\n]*\n)?'
        r'(?:\| pushpin_mapsize\s*=\s*[^\n]*\n)?',
        re.MULTILINE
    )
    
    if pushpin_pattern.search(content):
        # Replace existing pushpin block
        content = pushpin_pattern.sub(pushpin_params + '\n', content)
    else:
        # No pushpin block exists - add after map_caption or image_map2
        # Find map_caption line
        map_caption_pattern = re.compile(
            r'(\| map_caption\s*=\s*[^\n]*\n)'
            r'(?:\| mapsize\s*=\s*[^\n]*\n)?'
            r'(?:\| image_map2\s*=\s*[^\n]*\n)?'
            r'(?:\| map2_caption\s*=\s*[^\n]*\n)?',
            re.MULTILINE
        )
        match = map_caption_pattern.search(content)
        if match:
            content = content[:match.end()] + pushpin_params + '\n' + content[match.end():]
        else:
            # Fallback: add after image_map line
            image_map_pattern = re.compile(r'(\| image_map\s*=\s*[^\n]*\n)', re.MULTILINE)
            match = image_map_pattern.search(content)
            if match:
                content = content[:match.end()] + pushpin_params + '\n' + content[match.end():]
            else:
                print(f"  WARNING: Could not find insertion point for {city_name}")
                return content
    
    # Now handle lat/long params - they might already exist but be empty
    lat_long_params = {
        'latd': dms['latd'],
        'latm': dms['latm'],
        'lats': dms['lats'],
        'latNS': dms['latNS'],
        'longd': dms['longd'],
        'longm': dms['longm'],
        'longs': dms['longs'],
        'longEW': dms['longEW'],
    }
    
    for param, value in lat_long_params.items():
        # Check if param exists in the infobox
        pattern = re.compile(rf'\| {param}\s*=\s*([^\n]*)')
        match = pattern.search(content)
        if match:
            existing_val = match.group(1).strip()
            if not existing_val:
                # Empty value - fill it in
                content = content[:match.start()] + f'| {param} = {value}' + content[match.end():]
            # If it already has a value, leave it (don't overwrite)
        # If param doesn't exist, it was already added in the pushpin block above
    
    return content


# ── Login ──────────────────────────────────────────────────────────────────
with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)

wiki_url = config['wiki']['url']
session = requests.Session()
headers = {'User-Agent': 'Takeru-Sync/1.0'}

print("Logging in...")
login_token_resp = session.get(wiki_url, params={'action':'query','meta':'tokens','type':'login','format':'json'}, headers=headers)
login_token = login_token_resp.json()['query']['tokens']['logintoken']
session.post(wiki_url, data={'action':'login','lgname':config['wiki']['bot_username'],'lgpassword':config['wiki']['bot_password'],'lgtoken':login_token,'format':'json'}, headers=headers)

csrf_resp = session.get(wiki_url, params={'action':'query','meta':'tokens','format':'json'}, headers=headers)
csrf_token = csrf_resp.json()['query']['tokens']['csrftoken']
print("Logged in successfully.")

# ── Process each city ──────────────────────────────────────────────────────
for city_name, (lat, lon, notes) in CITIES.items():
    print(f"\n{'='*60}")
    print(f"Processing: {city_name} ({notes})")
    print(f"Coordinates: {lat}°S {lon}°E")
    
    dms = decimal_to_dms(lat, lon)
    print(f"DMS: {dms['latd']}°{dms['latm']}'{dms['lats']}\"{dms['latNS']} {dms['longd']}°{dms['longm']}'{dms['longs']}\"{dms['longEW']}")
    
    # Fetch current page content
    resp = session.get(wiki_url, params={
        'action': 'query',
        'titles': city_name,
        'prop': 'revisions',
        'rvprop': 'content',
        'format': 'json'
    }, headers=headers)
    
    data = resp.json()
    pages = data['query']['pages']
    page_id = list(pages.keys())[0]
    
    if page_id == '-1' or 'revisions' not in pages[page_id]:
        print(f"  SKIP: Page '{city_name}' not found on wiki")
        continue
    
    content = pages[page_id]['revisions'][0]['*']
    original_len = len(content)
    
    # Modify the infobox
    updated = add_pushpin_to_infobox(content, dms, city_name)
    
    if updated == content:
        print(f"  NO CHANGE: Content unchanged")
        continue
    
    # Push the updated content
    resp = session.post(wiki_url, data={
        'action': 'edit',
        'title': city_name,
        'text': updated,
        'summary': f'Add pushpin map (Okaiken) and coordinates to infobox',
        'bot': True,
        'token': csrf_token,
        'format': 'json'
    }, headers=headers, timeout=180)
    
    result = resp.json()
    if 'edit' in result:
        revid = result['edit'].get('newrevid', result['edit'].get('result', '?'))
        print(f"  OK: Pushed {city_name} (revid {revid}, {len(updated)} chars, was {original_len})")
    else:
        print(f"  FAIL: {result}")

print(f"\n{'='*60}")
print("Done! All cities processed.")
