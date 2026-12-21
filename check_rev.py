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

for title in ['Revolution The Chosen One', 'Revolution: The Chosen One']:
    resp = session.get(wiki_url, params={
        'action':'query','titles':title,'prop':'revisions','rvprop':'content|ids','rvlimit':1,'format':'json','redirects':True
    }, headers=headers)
    data = resp.json()
    pages = data.get('query', {}).get('pages', {})
    redirects = data.get('query', {}).get('redirects', [])
    for pid, pdata in pages.items():
        rev = pdata.get('revisions', [{}])[0] if pdata.get('revisions') else {}
        content = (rev.get('*', '') or '')[:100]
        actual = pdata.get('title', '?')
        print(f'Query: {title}')
        print(f'  Resolved: {actual} (id={pid}), redirects={redirects}')
        print(f'  Content: {content[:80]}')
