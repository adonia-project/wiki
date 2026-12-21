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

# All macron titles I pushed to - check if the size DECREASED from my push
macron_titles = [
    "Anj\u014d Motonobu", "Heitar\u014d Seda", "K\u014dki Hirota", "Sh\u014d Konoe",
    "Ichir\u014d Hatoyama", "Jun'ichir\u014d Okazaki", "Kiichir\u014d Hiranuma",
    "Kentar\u014d Tokuyama", "Masazumi Kat\u014d", "Reijir\u014d Masuko",
    "Reijir\u014d Wakatsuki", "Ry\u016bichi Koyanagi",
    "Takaaki Kat\u014d",
]

for title in macron_titles:
    resp = session.get(wiki_url, params={
        'action':'query',
        'titles':title,
        'prop':'revisions',
        'rvprop':'ids|size|comment',
        'rvlimit':3,
        'format':'json'
    }, headers=headers)
    data = resp.json()
    pages = data.get('query', {}).get('pages', {})
    for pid, pdata in pages.items():
        revs = pdata.get('revisions', [])
        if len(revs) >= 2:
            current = revs[0]
            prev = revs[1]
            diff = current.get('size', 0) - prev.get('size', 0)
            marker = " *** SHRINK" if diff < -100 else (" *** GROWTH" if diff > 100 else "")
            if marker:
                print(f"{title}: current={current.get('size')} prev={prev.get('size')} diff={diff}{marker}")
                print(f"  current revid={current.get('revid')} comment={current.get('comment','')[:60]}")
                print(f"  prev revid={prev.get('revid')} comment={prev.get('comment','')[:60]}")
