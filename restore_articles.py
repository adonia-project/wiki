import requests, json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)

wiki_url = config['wiki']['url']
session = requests.Session()
headers = {'User-Agent': 'Takeru-Sync/1.0'}

login_token_resp = session.get(wiki_url, params={'action':'query','meta':'tokens','type':'login','format':'json'}, headers=headers)
login_token = login_token_resp.json()['query']['tokens']['logintoken']
session.post(wiki_url, data={'action':'login','lgname':config['wiki']['bot_username'],'lgpassword':config['wiki']['bot_password'],'lgtoken':login_token,'format':'json'}, headers=headers)

csrf_resp = session.get(wiki_url, params={'action':'query','meta':'tokens','format':'json'}, headers=headers)
csrf_token = csrf_resp.json()['query']['tokens']['csrftoken']

# Articles to restore: (title, good_revid)
restores = [
    ("Fumio Got\u014d", 16200),
    ("Tago Sh\u014dka", 16372),
    ("Tadahisa J\u014dhei", 16236),
]

for title, good_revid in restores:
    # Get the good revision content
    resp = session.get(wiki_url, params={
        'action':'query',
        'revids':good_revid,
        'prop':'revisions',
        'rvprop':'content',
        'format':'json'
    }, headers=headers)
    data = resp.json()
    pages = data.get('query', {}).get('pages', {})
    content = None
    for pid, pdata in pages.items():
        revs = pdata.get('revisions', [])
        if revs:
            content = revs[0].get('*', '')

    if not content:
        print(f"FAIL: Could not get revid {good_revid} for {title}")
        continue

    # Apply Fenia -> Shansi rename
    content = content.replace('Fenia', 'Shansi').replace('fenia', 'shansi')

    # Push restored content
    resp = session.post(wiki_url, data={
        'action':'edit',
        'title':title,
        'text':content,
        'summary':f'Restore article content from revid {good_revid} (accidentally overwritten) + Fenia->Shansi rename',
        'bot':True,
        'token':csrf_token,
        'format':'json'
    }, headers=headers, timeout=120)
    result = resp.json()
    if 'edit' in result:
        new_revid = result['edit'].get('newrevid', result['edit'].get('result', '?'))
        print(f"OK: {title} restored from revid {good_revid} -> new revid {new_revid} ({len(content)} chars)")
    else:
        print(f"FAIL: {title}: {result}")
