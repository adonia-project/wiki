import requests
import json
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

wp_api = 'https://en.wikipedia.org/w/api.php'
ta_api = 'https://talod.miraheze.org/w/api.php'

# Load credentials from sync_config.json
with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)

templates_dir = r'B:\02_GIT CONNECTED\wiki\templates'
os.makedirs(templates_dir, exist_ok=True)

targets = [
    # Subpages of the main batch
    ('Template:Cite report/doc', 'Cite_report_doc.mediawiki'),
    ('Template:Citation/identifier/doc', 'Citation_identifier_doc.mediawiki'),
    # Direct child templates called by Citation/identifier
    ('Template:ISBN', 'ISBN.mediawiki'),
    ('Template:Citation error', 'Citation_error.mediawiki'),
    # Direct Lua module called by Template:ISBN
    ('Module:CS1 identifiers', 'Module_CS1_identifiers.lua'),
    # Subpage docs of the child templates
    ('Template:ISBN/doc', 'ISBN_doc.mediawiki'),
    ('Template:Citation error/doc', 'Citation_error_doc.mediawiki'),
    ('Module:CS1 identifiers/doc', 'Module_CS1_identifiers_doc.mediawiki'),
]

wp_session = requests.Session()
wp_session.headers.update({'User-Agent': 'Takeru-Template-Sync/1.0 (https://talod.miraheze.org)'})

ta_session = requests.Session()
ta_session.headers.update({'User-Agent': 'Takeru-Sync/1.0'})

# 1. Fetch from Wikipedia
print("--- PULLING FROM WIKIPEDIA ---")
pages_content = {}
for title, filename in targets:
    r = wp_session.get(wp_api, params={
        'action': 'query', 'titles': title,
        'prop': 'revisions', 'rvprop': 'content',
        'rvslots': 'main', 'format': 'json', 'formatversion': '2'
    })
    pages = r.json()['query']['pages']
    if not pages or 'missing' in pages[0] or 'revisions' not in pages[0]:
        print(f"FAILED to fetch {title} (missing on WP)")
        continue
    content = pages[0]['revisions'][0]['slots']['main']['content']
    out_path = os.path.join(templates_dir, filename)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(content)
    pages_content[title] = (out_path, content)
    print(f"Pulled {title} -> {filename} ({len(content)} chars)")

# 2. Login to TALOD
print("\n--- LOGGING IN TO TALOD ---")
login_token_resp = ta_session.get(ta_api, params={'action':'query','meta':'tokens','type':'login','format':'json'})
login_token = login_token_resp.json()['query']['tokens']['logintoken']
login_res = ta_session.post(ta_api, data={
    'action': 'login',
    'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'],
    'lgtoken': login_token,
    'format': 'json'
})
print("Login status:", login_res.json().get('login', {}).get('result', 'FAIL'))

csrf_resp = ta_session.get(ta_api, params={'action':'query','meta':'tokens','format':'json'})
csrf_token = csrf_resp.json()['query']['tokens']['csrftoken']

# 3. Push to TALOD
print("\n--- PUSHING TO TALOD ---")
results = {}
for title, (filepath, content) in pages_content.items():
    summary = f"Imported {title} from Wikipedia (child/dependency of cite batch)"
    resp = ta_session.post(ta_api, data={
        'action': 'edit',
        'title': title,
        'text': content,
        'summary': summary,
        'bot': True,
        'token': csrf_token,
        'format': 'json'
    }, timeout=180)
    res = resp.json()
    if 'edit' in res:
        revid = res['edit'].get('newrevid', res['edit'].get('result', '?'))
        print(f"OK: {title} pushed (revid {revid}, {len(content)} chars)")
        results[title] = {'status': 'OK', 'revid': revid, 'size': len(content)}
    else:
        print(f"FAIL: {title} -> {res}")
        results[title] = {'status': 'FAIL', 'error': res}

print("\n--- BATCH COMPLETED ---")
