"""Add pushpin_map=Okaiken and lat/long coordinates to city infoboxes.

Handles both padded (=) and compact (=) infobox formats.
Correct page titles for redirect targets.
"""
import requests, json, sys, re, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# ── City data ──────────────────────────────────────────────────────────────
# wiki_title → (lat_decimal, lon_decimal, notes)
CITIES = {
    "Shinagawa, Miyagi":  (16.52192, 156.49518,  "Miyagi Prefecture"),
    "Minatojima":         (19.31111, 164.13194,  "Seto Prefecture"),
    "Aizawa, Aizawa":     (14.01764, 162.53957,  "Aizawa Prefecture"),
}

def decimal_to_dms(lat, lon):
    """Convert decimal degrees to DMS components for Infobox settlement."""
    lat_abs = abs(lat)
    lon_abs = abs(lon)
    latd = int(lat_abs)
    latm = int((lat_abs - latd) * 60)
    lats = round(((lat_abs - latd) * 60 - latm) * 60)
    if lats == 60: lats = 0; latm += 1
    if latm == 60: latm = 0; latd += 1
    longd = int(lon_abs)
    longm = int((lon_abs - longd) * 60)
    longs = round(((lon_abs - longd) * 60 - longm) * 60)
    if longs == 60: longs = 0; longm += 1
    if longm == 60: longm = 0; longd += 1
    latNS = "S" if lat < 0 else "N"
    longEW = "E" if lon >= 0 else "W"
    return {
        'latd': latd, 'latm': latm, 'lats': lats, 'latNS': latNS,
        'longd': longd, 'longm': longm, 'longs': longs, 'longEW': longEW,
    }


def add_pushpin_to_infobox(content, dms, city_name):
    """Add pushpin_map=Okaiken and lat/long params to Infobox settlement.
    
    Handles both padded (=) and compact (=) infobox formats.
    """
    if '{{Infobox settlement' not in content and '{{infobox settlement' not in content:
        print(f"  WARNING: No Infobox settlement found for {city_name}")
        return content

    # Detect padding style by checking the first few params
    padded_match = re.search(r'\|\s+\w+\s+=', content[:2000])
    use_padding = bool(padded_match)
    
    if use_padding:
        # Use padded format: | param_name             = value
        pushpin_block = """| pushpin_map             = Okaiken
| pushpin_label_position = 
| pushpin_map_alt        = 
| pushpin_map_caption    = Location in Okaiken
| latd                   = {latd}
| latm                   = {latm}
| lats                   = {lats}
| latNS                  = {latNS}
| longd                  = {longd}
| longm                  = {longm}
| longs                  = {longs}
| longEW                 = {longEW}""".format(**dms)
    else:
        # Use compact format: | param = value
        pushpin_block = """| pushpin_map = Okaiken
| pushpin_label_position = 
| pushpin_map_alt = 
| pushpin_map_caption = Location in Okaiken
| latd = {latd}
| latm = {latm}
| lats = {lats}
| latNS = {latNS}
| longd = {longd}
| longm = {longm}
| longs = {longs}
| longEW = {longEW}""".format(**dms)

    # Strategy 1: If pushpin_map already exists, replace the entire pushpin block
    pushpin_pattern = re.compile(
        r'\|\s+pushpin_map\s*=\s*[^\n]*\n'
        r'(?:\|\s+pushpin_label_position\s*=\s*[^\n]*\n)?'
        r'(?:\|\s+pushpin_map_alt\s*=\s*[^\n]*\n)?'
        r'(?:\|\s+pushpin_map_caption\s*=\s*[^\n]*\n)?'
        r'(?:\|\s+pushpin_mapsize\s*=\s*[^\n]*\n)?',
    )
    
    if pushpin_pattern.search(content):
        content = pushpin_pattern.sub(pushpin_block + '\n', content)
        # Also fill in any existing empty lat/long params
        content = fill_lat_long(content, dms, use_padding)
        return content

    # Strategy 2: Insert after map_caption line (padded or compact)
    map_caption_pattern = re.compile(
        r'(\|\s+map_caption\s*=\s*[^\n]*\n)'
        r'(?:\|\s+mapsize\s*=\s*[^\n]*\n)?'
        r'(?:\|\s+image_map2\s*=\s*[^\n]*\n)?'
        r'(?:\|\s+map2_caption\s*=\s*[^\n]*\n)?',
    )
    match = map_caption_pattern.search(content)
    if match:
        content = content[:match.end()] + pushpin_block + '\n' + content[match.end():]
        content = fill_lat_long(content, dms, use_padding)
        return content

    # Strategy 3: Insert after coordinates line (for infoboxes without image_map)
    coord_pattern = re.compile(
        r'(\|\s+coordinates\s*=\s*\{\{[^\n]*\}\}\n)'
    )
    match = coord_pattern.search(content)
    if match:
        content = content[:match.end()] + pushpin_block + '\n' + content[match.end():]
        content = fill_lat_long(content, dms, use_padding)
        return content

    # Strategy 4: Insert after image_map line
    image_map_pattern = re.compile(r'(\|\s+image_map\s*=\s*[^\n]*\n)')
    match = image_map_pattern.search(content)
    if match:
        content = content[:match.end()] + pushpin_block + '\n' + content[match.end():]
        content = fill_lat_long(content, dms, use_padding)
        return content

    print(f"  WARNING: Could not find insertion point for {city_name}")
    return content


def fill_lat_long(content, dms, use_padding):
    """Fill in empty lat/long params if they already exist in the infobox."""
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
        # Match padded or compact format
        pattern = re.compile(rf'(\|\s+{param}\s*=\s*)([^\n]*)')
        match = pattern.search(content)
        if match:
            existing_val = match.group(2).strip()
            if not existing_val:
                # Empty value - fill it in
                content = content[:match.start(2)] + str(value) + content[match.end(2):]
    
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
print("Done!")
