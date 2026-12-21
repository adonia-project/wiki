"""Upload Sanese armour images to Miraheze wiki."""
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

# Upload each PNG
images = sorted(f for f in os.listdir(IMAGE_DIR) if f.endswith('.png'))
print(f"\nFound {len(images)} images to upload.\n")

for img_name in images:
    img_path = os.path.join(IMAGE_DIR, img_name)
    file_size = os.path.getsize(img_path)
    print(f"Uploading {img_name} ({file_size:,} bytes)...")

    with open(img_path, 'rb') as f:
        img_content = f.read()

    resp = session.post(wiki_url, files={
        'action': (None, 'upload'),
        'filename': (None, img_name),
        'comment': (None, f'Upload image for Sanese armour article: {img_name}'),
        'ignorewarnings': (None, '1'),
        'token': (None, csrf_token),
        'format': (None, 'json'),
        'file': (img_name, img_content, 'image/png'),
    }, headers=headers, timeout=300)

    result = resp.json()
    if 'error' in result:
        print(f"  ERROR: {result['error']}")
    elif 'warnings' in result and 'upload' in result.get('warnings', {}):
        print(f"  Warning: {result['warnings']['upload']}")
    else:
        print(f"  Success: {result.get('upload', result)}")

print("\nDone.")
