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

# These macron titles were incorrectly set as redirects to non-macron titles
# in the first fix script. Now the non-macron titles redirect TO the macron titles,
# so the macron titles need to be full articles (which they already are from the
# second fix). But let me verify they're NOT still redirects.

check_titles = [
    "Ichir\u014d Hatoyama",
    "Jun'ichir\u014d Okazaki",
    "Kiichir\u014d Hiranuma",
    "Kentar\u014d Tokuyama",
    "Masazumi Kat\u014d",
    "Reijir\u014d Masuko",
    "Reijir\u014d Wakatsuki",
    "Ry\u016bichi Koyanagi",
    "Tadahisa J\u014dhei",
    "Tago Sh\u014dka",
    "Takaaki Kat\u014d",
    "Fumio Got\u014d",
]

for title in check_titles:
    resp = session.get(wiki_url, params={
        'action':'query','titles':title,'prop':'revisions','rvprop':'content','rvlimit':1,'format':'json','redirects':True
    }, headers=headers)
    data = resp.json()
    pages = data.get('query', {}).get('pages', {})
    redirects = data.get('query', {}).get('redirects', [])
    for pid, pdata in pages.items():
        rev = pdata.get('revisions', [{}])[0] if pdata.get('revisions') else {}
        content = (rev.get('*', '') or '')[:100]
        is_redirect = content.strip().startswith('#REDIRECT') or content.strip().startswith('#redirect')
        status = "REDIRECT (BROKEN)" if is_redirect else "ARTICLE (OK)"
        print(f"{title}: {status}  redirects={redirects}")
        if is_redirect:
            print(f"  Content: {content[:80]}")
