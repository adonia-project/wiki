import requests, json, sys
sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r'B:\02_GIT CONNECTED\wiki\sync_config.json'
with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    config = json.load(f)

api_url = config['wiki']['url']
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/2.0 (Letta Code)'})

# Login
r = session.get(api_url, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
token = r.json()['query']['tokens']['logintoken']
r = session.post(api_url, data={
    'action': 'login', 'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'], 'lgtoken': token, 'format': 'json'
})

# Get revision history
r = session.get(api_url, params={
    'action': 'query', 'titles': 'Okami Metro', 'prop': 'revisions',
    'rvprop': 'ids|timestamp|size', 'rvlimit': 10, 'format': 'json'
})
revs = r.json()['query']['pages']
for pageid, page in revs.items():
    if 'revisions' in page:
        for rev in page['revisions']:
            print(f"  rev {rev['revid']}: {rev['timestamp']} size={rev['size']}")

# Get the previous revision (before our push at rev 23288)
# Let's try rev 23287
r = session.get(api_url, params={
    'action': 'parse', 'oldid': 23287, 'prop': 'wikitext', 'format': 'json'
})
if 'parse' in r.json():
    old_wikitext = r.json()['parse']['wikitext']['*']
    output_path = r'B:\02_GIT CONNECTED\wiki\articles\Okami Metro OLD.mediawiki'
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(old_wikitext)
    print(f"\nOld version saved: {len(old_wikitext)} characters")
else:
    print(f"\nCould not get old revision: {r.json()}")
