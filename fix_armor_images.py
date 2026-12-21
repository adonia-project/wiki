"""Upload ExposedShoulderVulnerability.png and revert MotonobuAnjoonBoat.png on wiki."""
import requests, json, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

IMAGE_DIR = r"C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\07_MAIN WIKI\14_SENGOKU PERIOD\Sanese Armor"
CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"

with open(CONFIG_PATH, 'r') as f:
    config = json.load(f)

wiki_url = config['wiki']['url']
session = requests.Session()
headers = {'User-Agent': 'Takeru-Sync/2.0 (Letta Code)'}

# Login
print("Logging in...")
login_token_resp = session.get(wiki_url, params={'action':'query','meta':'tokens','type':'login','format':'json'}, headers=headers)
login_token = login_token_resp.json()['query']['tokens']['logintoken']
session.post(wiki_url, data={'action':'login','lgname':config['wiki']['bot_username'],'lgpassword':config['wiki']['bot_password'],'lgtoken':login_token,'format':'json'}, headers=headers)
csrf_resp = session.get(wiki_url, params={'action':'query','meta':'tokens','format':'json'}, headers=headers)
csrf_token = csrf_resp.json()['query']['tokens']['csrftoken']
print("Logged in.")

# Step 1: Get the file history of MotonobuAnjoonBoat.png to find the old version to revert to
print("\nGetting file history for MotonobuAnjoonBoat.png...")
r = session.get(wiki_url, params={
    'action': 'query',
    'titles': 'File:MotonobuAnjoonBoat.png',
    'prop': 'imageinfo',
    'iiprop': 'timestamp|archivename|user',
    'iilimit': '10',
    'format': 'json'
}, headers=headers)

data = r.json()
pages = data['query']['pages']
page = list(pages.values())[0]
if 'imageinfo' in page:
    for ii in page['imageinfo']:
        print(f"  {ii.get('timestamp', '?')} | archivename={ii.get('archivename', 'N/A')} | user={ii.get('user', '?')}")
    
    # Find the previous version (not the one we just uploaded)
    # The one we uploaded has timestamp 2026-07-08T22:42:29Z
    # We need the archivename of the version before ours
    old_versions = [ii for ii in page['imageinfo'] if ii.get('archivename')]
    if old_versions:
        # The most recent archived version is the one we just overwrote
        old_archivename = old_versions[0]['archivename']
        print(f"\n  Reverting to: {old_archivename}")
        
        # Step 2: Revert MotonobuAnjoonBoat.png using filerevert
        print("\nReverting MotonobuAnjoonBoat.png to previous version...")
        r = session.post(wiki_url, data={
            'action': 'filerevert',
            'filename': 'MotonobuAnjoonBoat.png',
            'archivename': old_archivename,
            'comment': 'Revert: incorrectly overwritten with wrong image. Restoring original MotonobuAnjoonBoat.png.',
            'token': csrf_token,
            'format': 'json'
        }, headers=headers)
        result = r.json()
        if 'error' in result:
            print(f"  ERROR: {result['error']}")
        else:
            print(f"  Revert result: {result.get('filerevert', result)}")
    else:
        print("  No archived versions found to revert to.")
else:
    print("  No imageinfo found.")

# Step 3: Upload ExposedShoulderVulnerability.png
print("\nUploading ExposedShoulderVulnerability.png...")
img_path = os.path.join(IMAGE_DIR, "ExposedShoulderVulnerability.png")
img_size = os.path.getsize(img_path)
print(f"  Size: {img_size:,} bytes")

with open(img_path, 'rb') as f:
    img_content = f.read()

resp = session.post(wiki_url, files={
    'action': (None, 'upload'),
    'filename': (None, 'ExposedShoulderVulnerability.png'),
    'comment': (None, 'Upload image for Sanese armour article: ExposedShoulderVulnerability.png'),
    'ignorewarnings': (None, '1'),
    'token': (None, csrf_token),
    'format': (None, 'json'),
    'file': ('ExposedShoulderVulnerability.png', img_content, 'image/png'),
}, headers=headers, timeout=300)

result = resp.json()
if 'error' in result:
    print(f"  ERROR: {result['error']}")
else:
    print(f"  Success: {result.get('upload', {}).get('result', result)}")

print("\nDone.")
