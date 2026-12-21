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

# Check revision history for the 3 damaged articles
titles = ["Fumio Got\u014d", "Tago Sh\u014dka", "Tadahisa J\u014dhei"]

for title in titles:
    resp = session.get(wiki_url, params={
        'action':'query',
        'titles':title,
        'prop':'revisions',
        'rvprop':'ids|timestamp|size|comment',
        'rvlimit':5,
        'format':'json'
    }, headers=headers)
    data = resp.json()
    pages = data.get('query', {}).get('pages', {})
    print(f"\n=== {title} ===")
    for pid, pdata in pages.items():
        for rev in pdata.get('revisions', []):
            print(f"  revid={rev.get('revid')} size={rev.get('size')} comment={rev.get('comment','')[:80]} ts={rev.get('timestamp')}")
