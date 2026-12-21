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

# Check WITHOUT following redirects
check_titles = [
    "Ichiro Hatoyama", "Junichiro Okazaki", "Kiichiro Hiranuma",
    "Kentaro Tokuyama", "Masazumi Kato", "Reijiro Masuko",
    "Reijiro Wakatsuki", "Ryuichi Koyanagi", "Tadahisa Johei",
    "Tago Shoka", "Takaaki Kato", "Fumio Goto",
    "Anjo Motonobu", "Heitaro Seda", "Koki Hirota", "Sho Konoe",
    "Takeo Fukuda", "Revolution The Chosen One",
]

for title in check_titles:
    resp = session.get(wiki_url, params={
        'action':'query','titles':title,'prop':'revisions','rvprop':'content','rvlimit':1,'format':'json'
        # NO 'redirects' param = don't follow redirects
    }, headers=headers)
    data = resp.json()
    pages = data.get('query', {}).get('pages', {})
    for pid, pdata in pages.items():
        rev = pdata.get('revisions', [{}])[0] if pdata.get('revisions') else {}
        content = (rev.get('*', '') or '')[:100]
        is_redirect = content.strip().startswith('#REDIRECT') or content.strip().startswith('#redirect')
        if is_redirect:
            target = content.split('[[')[1].split(']]')[0] if '[[' in content else '?'
            print(f"OK: {title} -> [[{target}]]")
        else:
            print(f"NOT REDIRECT: {title} (content: {content[:60]})")
