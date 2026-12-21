import requests, json, sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)

wiki_url = config['wiki']['url']
bot_user = config['wiki']['bot_username']
bot_pass = config['wiki']['bot_password']

session = requests.Session()
headers = {'User-Agent': 'Takeru-Sync/1.0'}

login_token_resp = session.get(wiki_url, params={'action':'query','meta':'tokens','type':'login','format':'json'}, headers=headers)
login_token = login_token_resp.json()['query']['tokens']['logintoken']
login_resp = session.post(wiki_url, data={'action':'login','lgname':bot_user,'lgpassword':bot_pass,'lgtoken':login_token,'format':'json'}, headers=headers)
print('Login:', login_resp.json()['login']['result'])

csrf_resp = session.get(wiki_url, params={'action':'query','meta':'tokens','format':'json'}, headers=headers)
csrf_token = csrf_resp.json()['query']['tokens']['csrftoken']

BASE = 'B:/02_GIT CONNECTED/wiki/articles'

# 1. Re-create macron redirects that were destroyed
# Format: (macron_title, target_non_macron_title)
redirect_fixes = [
    ("Ichir\u014d Hatoyama", "Ichiro Hatoyama"),
    ("Jun'ichir\u014d Okazaki", "Junichiro Okazaki"),
    ("Kiichir\u014d Hiranuma", "Kiichiro Hiranuma"),
    ("Kentar\u014d Tokuyama", "Kentaro Tokuyama"),
    ("Masazumi Kat\u014d", "Masazumi Kato"),
    ("Reijir\u014d Masuko", "Reijiro Masuko"),
    ("Reijir\u014d Wakatsuki", "Reijiro Wakatsuki"),
    ("Ry\u016bichi Koyanagi", "Ryuichi Koyanagi"),
    ("Tadahisa J\u014dhei", "Tadahisa Johei"),
    ("Tago Sh\u014dka", "Tago Shoka"),
    ("Takaaki Kat\u014d", "Takaaki Kato"),
    ("Fumio Got\u014d", "Fumio Goto"),
]

print("=== Creating macron redirects ===")
success = 0
for macron_title, target in redirect_fixes:
    redirect_content = f"#REDIRECT [[{target}]]"
    try:
        resp = session.post(wiki_url, data={
            'action':'edit',
            'title':macron_title,
            'text':redirect_content,
            'summary':f'Re-create macron redirect to [[{target}]] (restored after batch push)',
            'bot':True,
            'token':csrf_token,
            'format':'json'
        }, headers=headers, timeout=60)
        result = resp.json()
        if 'edit' in result:
            revid = result['edit'].get('newrevid', result['edit'].get('result', 'nochange'))
            print(f"OK: {macron_title} -> {target} (revid {revid})")
            success += 1
        else:
            print(f"FAIL: {macron_title} -> {target}: {result}")
    except Exception as e:
        print(f"ERROR: {macron_title}: {e}")

print(f"\nRedirect fixes: {success}/{len(redirect_fixes)}")

# 2. Fix Takeo Fukuda - redirect loop
# Read the actual content from local file
fukuda_path = os.path.join(BASE, "Countries/Okaiken/Fukuda Takeo.mediawiki")
if os.path.exists(fukuda_path):
    with open(fukuda_path, 'r', encoding='utf-8') as f:
        fukuda_content = f.read()
    print(f"\n=== Fixing Takeo Fukuda (redirect loop) ===")
    print(f"Local file has {len(fukuda_content)} chars")
    # Check if it's just a redirect
    if fukuda_content.strip().startswith('#REDIRECT'):
        print("Local file is also a redirect - need to find the real content")
    else:
        resp = session.post(wiki_url, data={
            'action':'edit',
            'title':'Takeo Fukuda',
            'text':fukuda_content,
            'summary':'Fix redirect loop - restore article content',
            'bot':True,
            'token':csrf_token,
            'format':'json'
        }, headers=headers, timeout=120)
        result = resp.json()
        if 'edit' in result:
            revid = result['edit'].get('newrevid', 'nochange')
            print(f"OK: Takeo Fukuda restored (revid {revid}, {len(fukuda_content)} chars)")
        else:
            print(f"FAIL: Takeo Fukuda: {result}")
else:
    print(f"\nTakeo Fukuda local file not found at {fukuda_path}")
    # Search for it
    for root, dirs, files in os.walk(BASE):
        for f in files:
            if 'Fukuda' in f and 'Takeo' in f:
                print(f"  Found: {os.path.join(root, f)}")

# 3. Fix Nakamizu - check what happened
print("\n=== Checking Nakamizu ===")
nakamizu_path = os.path.join(BASE, "Countries/Nakamizu/Nakamizu.mediawiki")
if os.path.exists(nakamizu_path):
    with open(nakamizu_path, 'r', encoding='utf-8') as f:
        nakamizu_content = f.read()
    print(f"Local file has {len(nakamizu_content)} chars")
    # Re-push
    resp = session.post(wiki_url, data={
        'action':'edit',
        'title':'Nakamizu',
        'text':nakamizu_content,
        'summary':'Restore Nakamizu article after rollback',
        'bot':True,
        'token':csrf_token,
        'format':'json'
    }, headers=headers, timeout=120)
    result = resp.json()
    if 'edit' in result:
        revid = result['edit'].get('newrevid', 'nochange')
        print(f"OK: Nakamizu restored (revid {revid}, {len(nakamizu_content)} chars)")
    else:
        print(f"FAIL: Nakamizu: {result}")
else:
    print(f"Nakamizu local file not found at {nakamizu_path}")

# 4. Also check: Revolution The Chosen One - missing colon
print("\n=== Checking Revolution The Chosen One ===")
rev_path = os.path.join(BASE, "Countries/Okaiken/Revolution The Chosen One.mediawiki")
if os.path.exists(rev_path):
    with open(rev_path, 'r', encoding='utf-8') as f:
        rev_content = f.read()
    # Check if it should be "Revolution: The Chosen One"
    print(f"Local file has {len(rev_content)} chars")
    print(f"First 200 chars: {rev_content[:200]}")
else:
    # Search
    for root, dirs, files in os.walk(BASE):
        for f in files:
            if 'Revolution' in f and 'Chosen' in f:
                full = os.path.join(root, f)
                print(f"Found: {full}")
