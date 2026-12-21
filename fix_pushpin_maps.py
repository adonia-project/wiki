"""Fix pushpin map issues for Shinagawa, Mito, Toyozawa, and Hinomae.

Issues:
1. Static image_map files are showing instead of pushpin maps - need to remove image_map
   or replace with pushpin map as the primary map display
2. Mito has duplicate empty lat/long params that override the filled ones
3. Toyozawa has wrong coordinates in the coordinates field
4. Hinomae says "Kagami Prefecture" instead of "Aomori Prefecture" in map_caption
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

# ── Define fixes per city ──────────────────────────────────────────────────

def fix_shinagawa(content):
    """Remove static image_map, keep pushpin_map as primary map."""
    # Remove image_map line and related static map lines
    content = re.sub(r'\|\s+image_map\s*=\s*Location of Shinagawa in Okaiken\.svg\n', '', content)
    content = re.sub(r'\|\s+mapsize\s*=\s*250px\n', '', content)
    content = re.sub(r'\|\s+map_caption\s*=\s*Location of Shinagawa in Okaiken\n', '', content)
    return content

def fix_mito(content):
    """Remove duplicate empty lat/long params, remove static image_map lines."""
    # Remove the duplicate empty lat/long params at the bottom of the pushpin block
    # These look like: | latd = | latm = | lats = | latNS = S
    content = re.sub(r'\|\s+latd\s*=\s*\|\s+latm\s*=\s*\|\s+lats\s*=\s*\|\s+latNS\s*=\s*S\n', '', content)
    content = re.sub(r'\|\s+longd\s*=\s*\|\s+longm\s*=\s*\|\s+longs\s*=\s*\|\s+longEW\s*=\s*E\n', '', content)
    
    # Also remove the static image_map lines (prefecture-level and national-level)
    content = re.sub(r'\|\s+image_map\s*=\s*\[\[File:Map of Mito Prefecture with Mito City highlighted\.svg\|250px\|Location of Mito in Mito Prefecture\]\]\n', '', content)
    content = re.sub(r'\|\s+mapsize\s*=\s*250px\n', '', content)
    content = re.sub(r'\|\s+map_caption\s*=\s*Location of Mito in Mito Prefecture\n', '', content)
    content = re.sub(r'\|\s+image_map2\s*=\s*\[\[File:Map of Okaiken with Mito highlighted\.svg\|200px\|Location of Mito in Okaiken\]\]\n', '', content)
    return content

def fix_toyozawa(content):
    """Remove static image_map, fix coordinates field."""
    # Remove static image_map lines
    content = re.sub(r'\|\s+image_map\s*=\s*Location of Toyozawa in Okaiken\.svg\n', '', content)
    content = re.sub(r'\|\s+map_alt\s*=\s*Location of Toyozawa in Okaiken\n', '', content)
    content = re.sub(r'\|\s+map_caption\s*=\s*Location of Toyozawa in Okaiken\n', '', content)
    
    # Fix coordinates - the current ones are wrong (19°18′40″S is Minatojima, not Toyozawa)
    # Toyozawa should be 20°29′54″S 164°15′04″E
    content = re.sub(
        r'\|\s+coordinates\s*=\s*\{\{coord\|19\|18\|40\|S\|164\|07\|55\|E\|[^}]*\}\}',
        '| coordinates             = {{coord|20|29|54|S|164|15|04|E|region:OK-29_type:city|display=inline,title}}',
        content
    )
    return content

def fix_hinomae(content):
    """Remove static image_map, fix map_caption."""
    # Remove static image_map lines
    content = re.sub(r'\|\s+image_map\s*=\s*Location of Hinomae in Okaiken\.svg\n', '', content)
    content = re.sub(r'\|\s+map_alt\s*=\s*Location of Hinomae in Okaiken\n', '', content)
    content = re.sub(r'\|\s+map_caption\s*=\s*Location of Hinomae in Kagami Prefecture, Okaiken\n', '', content)
    return content

FIXES = {
    "Shinagawa, Miyagi": (fix_shinagawa, "Remove static image_map, use pushpin map as primary map display"),
    "Mito": (fix_mito, "Remove duplicate empty lat/long params and static image_map, use pushpin map"),
    "Toyozawa": (fix_toyozawa, "Remove static image_map, fix coordinates (were Minatojima's)"),
    "Hinomae": (fix_hinomae, "Remove static image_map, use pushpin map as primary map display"),
}

for city_name, (fix_func, summary) in FIXES.items():
    print(f"\n{'='*60}")
    print(f"Processing: {city_name}")
    print(f"Summary: {summary}")
    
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
    original_len = len(content)
    
    # Apply fixes
    updated = fix_func(content)
    
    if updated == content:
        print(f"  NO CHANGE: Content unchanged")
        continue
    
    # Push the updated content
    resp = session.post(wiki_url, data={
        'action': 'edit',
        'title': city_name,
        'text': updated,
        'summary': summary,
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
