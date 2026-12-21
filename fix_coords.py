"""Add missing coordinates parameter to city infoboxes.

Shinagawa, Mito, and Hinomae are missing the | coordinates = {{coord|...}}
parameter, which is required for the pushpin map to render the dot.
"""
import requests, json, sys, re, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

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

# Coordinates to add: city → coord template string
COORDS = {
    "Shinagawa, Miyagi": "{{coord|16|31|19|S|156|29|43|E|region:OK-04_type:city|display=inline,title}}",
    "Mito":              "{{coord|20|51|12|S|164|25|22|E|region:OK-22_type:city|display=inline,title}}",
    "Hinomae":           "{{coord|26|30|0|S|168|0|0|E|region:OK-02_type:city|display=inline,title}}",
}

for city_name, coord_template in COORDS.items():
    print(f"\nProcessing: {city_name}")
    
    resp = session.get(wiki_url, params={
        'action': 'query', 'titles': city_name, 'prop': 'revisions',
        'rvprop': 'content', 'format': 'json'
    }, headers=headers)
    
    data = resp.json()
    pages = data['query']['pages']
    page_id = list(pages.keys())[0]
    
    if page_id == '-1' or 'revisions' not in pages[page_id]:
        print(f"  SKIP: Page not found")
        continue
    
    content = pages[page_id]['revisions'][0]['*']
    
    # Check if coordinates already exists
    if re.search(r'\|\s+coordinates\s*=\s*\{\{coord', content):
        print(f"  Already has coordinates, skipping")
        continue
    
    # Determine padding style
    padded_match = re.search(r'\|\s+\w+\s+=', content[:2000])
    use_padding = bool(padded_match)
    
    if use_padding:
        coord_line = f"| coordinates             = {coord_template}\n"
    else:
        coord_line = f"| coordinates = {coord_template}\n"
    
    # Insert after pushpin_map_caption line (or after pushpin_map_alt if no caption)
    # This keeps the coordinates near the pushpin params
    inserted = False
    
    # Try inserting after pushpin_map_caption
    match = re.search(r'(\|\s+pushpin_map_caption\s*=\s*[^\n]*\n)', content)
    if match:
        content = content[:match.end()] + coord_line + content[match.end():]
        inserted = True
    
    if not inserted:
        # Try inserting after pushpin_map_alt
        match = re.search(r'(\|\s+pushpin_map_alt\s*=\s*[^\n]*\n)', content)
        if match:
            content = content[:match.end()] + coord_line + content[match.end():]
            inserted = True
    
    if not inserted:
        # Try inserting after pushpin_map
        match = re.search(r'(\|\s+pushpin_map\s*=\s*[^\n]*\n)', content)
        if match:
            content = content[:match.end()] + coord_line + content[match.end():]
            inserted = True
    
    if not inserted:
        # Try inserting after settlement_type
        match = re.search(r'(\|\s+settlement_type\s*=\s*[^\n]*\n)', content)
        if match:
            content = content[:match.end()] + coord_line + content[match.end():]
            inserted = True
    
    if not inserted:
        print(f"  WARNING: Could not find insertion point")
        continue
    
    # Push
    resp = session.post(wiki_url, data={
        'action': 'edit',
        'title': city_name,
        'text': content,
        'summary': f'Add coordinates to infobox for pushpin map',
        'bot': True,
        'token': csrf_token,
        'format': 'json'
    }, headers=headers, timeout=180)
    
    result = resp.json()
    if 'edit' in result:
        revid = result['edit'].get('newrevid', result['edit'].get('result', '?'))
        print(f"  OK: Added coordinates (revid {revid})")
    else:
        print(f"  FAIL: {result}")

print("\nDone!")
