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

# For Nakamizu and AFA World Cup, find the revision BEFORE the auto-sync
# and restore that version
for title in ['Nakamizu', 'AFA World Cup']:
    # Get revision history
    r = session.get(API, params={
        'action': 'query', 'titles': title,
        'prop': 'revisions', 'rvprop': 'ids|timestamp|comment|user',
        'rvlimit': 5, 'format': 'json'
    }, timeout=30)
    pages = r.json()['query']['pages']
    for pid, page in pages.items():
        if 'revisions' in page:
            for rev in page['revisions']:
                print(f"{title} | rev={rev['revid']} | {rev['timestamp']} | {rev.get('user','?')} | {rev.get('comment','')[:80]}")

# Get the good version of Nakamizu (before auto-sync)
# The auto-sync rev was the most recent, so we need the second most recent
r = session.get(API, params={
    'action': 'query', 'titles': 'Nakamizu',
    'prop': 'revisions', 'rvprop': 'ids|content',
    'rvlimit': 2, 'format': 'json'
}, timeout=30)
pages = r.json()['query']['pages']
for pid, page in pages.items():
    if 'revisions' in page:
        revs = page['revisions']
        # Second revision is the good one
        if len(res) >= 2:
            good_content = revs[1]['*']
            good_revid = revs[1]['revid']
            print(f"Nakamizu: restoring to rev {good_revid}")
            r = session.post(API, data={
                'action': 'edit', 'title': 'Nakamizu',
                'text': good_content, 'bot': True,
                'summary': f'Restore to pre-auto-sync version (revid {good_revid})',
                'token': csrftoken, 'format': 'json'
            }, timeout=30)
            result = r.json()
            if 'edit' in result:
                print(f"OK: Nakamizu restored")
            else:
                print(f"FAIL: Nakamizu - {result}")

time.sleep(1)

# Same for AFA World Cup
r = session.get(API, params={
    'action': 'query', 'titles': 'AFA World Cup',
    'prop': 'revisions', 'rvprop': 'ids|content',
    'rvlimit': 2, 'format': 'json'
}, timeout=30)
pages = r.json()['query']['pages']
for pid, page in pages.items():
    if 'revisions' in page:
        revs = page['revisions']
        if len(revs) >= 2:
            good_content = revs[1]['*']
            good_revid = revs[1]['revid']
            print(f"AFA World Cup: restoring to rev {good_revid}")
            r = session.post(API, data={
                'action': 'edit', 'title': 'AFA World Cup',
                'text': good_content, 'bot': True,
                'summary': f'Restore to pre-auto-sync version (revid {good_revid})',
                'token': csrftoken, 'format': 'json'
            }, timeout=30)
            result = r.json()
            if 'edit' in result:
                print(f"OK: AFA World Cup restored")
            else:
                print(f"FAIL: AFA World Cup - {result}")
