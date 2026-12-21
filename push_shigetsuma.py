import requests, json, sys, io, os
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

filepath = os.path.join(r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken', 'Shigetsuma Honda.mediawiki')
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# Wiki title uses "Honda Shigetsuma" (surname first, Japanese order)
resp = session.post(wiki_url, data={
    'action':'edit',
    'title':'Honda Shigetsuma',
    'text':content,
    'summary':'New article: Honda Shigetsuma via Takeru (Letta Code auto-sync)',
    'bot':True,
    'token':csrf_token,
    'format':'json'
}, headers=headers, timeout=120)
result = resp.json()
if 'edit' in result:
    revid = result['edit'].get('newrevid', result['edit'].get('result', '?'))
    print(f'OK: Honda Shigetsuma pushed (revid {revid}, {len(content)} chars)')
else:
    print(f'FAIL: {result}')
