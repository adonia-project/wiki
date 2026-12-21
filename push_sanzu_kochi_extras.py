import requests, json, io, sys, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)
wiki_url = config['wiki']['url']
session = requests.Session()
headers = {'User-Agent': 'Takeru-Sync/1.0'}

r = session.get(wiki_url, params={'action':'query','meta':'tokens','type':'login','format':'json'}, headers=headers)
lt = r.json()['query']['tokens']['logintoken']
r = session.post(wiki_url, data={'action':'login','lgname':config['wiki']['bot_username'],'lgpassword':config['wiki']['bot_password'],'lgtoken':lt,'format':'json'}, headers=headers)
res = r.json()['login']['result']
print('Login:', res)
assert res == 'Success', res
r = session.get(wiki_url, params={'action':'query','meta':'tokens','format':'json'}, headers=headers)
csrf = r.json()['query']['tokens']['csrftoken']

PUSH = [
    (r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Okaiken.mediawiki', 'Okaiken'),
    (r'B:\02_GIT CONNECTED\wiki\articles\Templates\Template_Expressways of Okaiken.mediawiki', 'Template:Expressways of Okaiken'),
]
for path, title in PUSH:
    with io.open(path, encoding='utf-8') as f:
        content = f.read()
    r = session.post(wiki_url, data={'action':'edit','title':title,'text':content,
        'summary':'Sanzu-Kochi Link rename (Seto-Suzuka was mislabeled; Seto/Suzuka prefectures are on the O-5) via Takeru',
        'bot':True,'token':csrf,'format':'json'}, headers=headers, timeout=120)
    result = r.json()
    if 'edit' in result:
        print('OK:', title, '-', result['edit'].get('newrevid', result['edit'].get('result')))
    else:
        print('FAIL:', title, '-', str(result.get('error', result))[:200])
    time.sleep(5)
