import requests, json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)

wiki_url = config['wiki']['url']
bot_user = config['wiki']['bot_username']
bot_pass = config['wiki']['bot_password']

session = requests.Session()
headers = {'User-Agent': 'Takeru-Sync/1.0'}

# Login
login_token_resp = session.get(wiki_url, params={'action':'query','meta':'tokens','type':'login','format':'json'}, headers=headers)
login_token = login_token_resp.json()['query']['tokens']['logintoken']
login_resp = session.post(wiki_url, data={'action':'login','lgname':bot_user,'lgpassword':bot_pass,'lgtoken':login_token,'format':'json'}, headers=headers)
print('Login:', login_resp.json()['login']['result'])

# Check what exists at the WRONG titles (no macrons) and what the CORRECT titles are
wrong_titles = [
    "Ichiro Hatoyama",
    "Junichiro Okazaki",
    "Kiichiro Hiranuma",
    "Kentaro Tokuyama",
    "Masazumi Kato",
    "Reijiro Masuko",
    "Reijiro Wakatsuki",
    "Ryuichi Koyanagi",
    "Tadahisa Johei",
    "Tago Shoka",
    "Takaaki Kato",
    "Fumio Goto",
    "Takeo Fukuda",
]

# Check each title - does it redirect? What's the actual content?
for title in wrong_titles:
    resp = session.get(wiki_url, params={
        'action':'query',
        'titles':title,
        'prop':'revisions|redirects',
        'rvprop':'content|ids',
        'rvlimit':1,
        'format':'json',
        'redirects':True
    }, headers=headers)
    data = resp.json()
    pages = data.get('query', {}).get('pages', {})
    redirects = data.get('query', {}).get('redirects', [])

    for page_id, page_data in pages.items():
        rev = page_data.get('revisions', [{}])[0] if page_data.get('revisions') else {}
        content = rev.get('*', '')[:200] if rev.get('*') else '(empty)'
        is_redirect = content.startswith('#REDIRECT') or content.startswith('#redirect')
        print(f"\n=== {title} ===")
        print(f"  Page ID: {page_id}")
        print(f"  Title: {page_data.get('title', '?')}")
        print(f"  Redirects resolved: {redirects}")
        print(f"  Is redirect: {is_redirect}")
        print(f"  Content preview: {content[:150]}")
