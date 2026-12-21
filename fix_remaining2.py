import json, requests, sys, time

sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r') as f:
    config = json.load(f)

API = 'https://talod.miraheze.org/w/api.php'
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/1.0'})

# Login
r = session.get(API, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
logintoken = r.json()['query']['tokens']['logintoken']
r = session.post(API, data={
    'action': 'login', 'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'], 'lgtoken': logintoken, 'format': 'json'
})
print('Login:', r.json()['login']['result'])

# Get CSRF token
r = session.get(API, params={'action': 'query', 'meta': 'tokens', 'format': 'json'})
csrftoken = r.json()['query']['tokens']['csrftoken']

# Restore Nakamizu to rev 17059 (pre-auto-sync)
# Restore AFA World Cup to rev 17057 (pre-auto-sync)
restores = {
    'Nakamizu': 17059,
    'AFA World Cup': 17057,
}

for title, revid in restores.items():
    # Get the content of the good revision
    r = session.get(API, params={
        'action': 'query', 'revids': str(revid),
        'prop': 'revisions', 'rvprop': 'content',
        'format': 'json'
    }, timeout=30)
    pages = r.json()['query']['pages']
    for pid, page in pages.items():
        if 'revisions' in page:
            good_content = page['revisions'][0]['*']
            print(f"{title}: restoring to rev {revid} ({len(good_content)} chars)")
            r = session.post(API, data={
                'action': 'edit', 'title': title,
                'text': good_content, 'bot': True,
                'summary': f'Restore to pre-auto-sync version (revid {revid})',
                'token': csrftoken, 'format': 'json'
            }, timeout=60)
            result = r.json()
            if 'edit' in result:
                print(f"OK: {title} restored")
            else:
                print(f"FAIL: {title} - {str(result)[:200]}")
        else:
            print(f"FAIL: {title} - no content found for revid {revid}")
    time.sleep(1)
