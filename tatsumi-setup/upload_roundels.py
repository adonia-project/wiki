import requests, json, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

API_URL = config['wiki']['url']
S = requests.Session()
S.headers.update({'User-Agent': 'Takeru-Sync/1.0 (Letta Code)'})

# Login
r = S.get(API_URL, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
login_token = r.json()['query']['tokens']['logintoken']
r = S.post(API_URL, data={'action': 'login', 'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'], 'lgtoken': login_token, 'format': 'json'})
print(f"Login: {r.json().get('login', {}).get('result')}")

# Get CSRF token
r = S.get(API_URL, params={'action': 'query', 'meta': 'tokens', 'format': 'json'})
csrf_token = r.json()['query']['tokens']['csrftoken']

roundel_dir = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\roundels'

for filename in sorted(os.listdir(roundel_dir)):
    if not filename.endswith('.svg'):
        continue

    filepath = os.path.join(roundel_dir, filename)
    wiki_filename = f"File:{filename}"

    with open(filepath, 'rb') as f:
        svg_content = f.read()

    print(f"Uploading: {filename} ({len(svg_content)} bytes)")

    # Use multipart upload
    files = {
        'file': (filename, svg_content, 'image/svg+xml')
    }
    data = {
        'action': 'upload',
        'filename': filename,
        'comment': 'Okami Metro line roundel symbol',
        'text': f'Okami Metro {filename.replace("Okami Metro ", "").replace(" line symbol.svg", "")} line roundel symbol',
        'token': csrf_token,
        'format': 'json',
        'ignorewarnings': '1'
    }

    r = S.post(API_URL, files=files, data=data)

    try:
        result = r.json()
        if 'upload' in result:
            if result['upload']['result'] == 'Success':
                print(f"  OK: uploaded to {wiki_filename}")
            elif result['upload']['result'] == 'Warning':
                print(f"  WARNING: {result['upload'].get('warnings', {})}")
            else:
                print(f"  Result: {result['upload']['result']}")
        else:
            print(f"  Response: {result}")
    except:
        print(f"  Raw response: {r.text[:500]}")

    time.sleep(2)

print("\n=== Upload complete ===")
