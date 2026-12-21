import requests, json, os, time, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)

wiki_url = config['wiki']['url']
bot_user = config['wiki']['bot_username']
bot_pass = config['wiki']['bot_password']

session = requests.Session()
headers = {'User-Agent': 'Takeru-Sync/1.0'}

login_token_resp = session.get(wiki_url, params={'action':'query','meta':'tokens','type':'login','format':'json'}, headers=headers)
login_token = login_token_resp.json()['query']['tokens']['logintoken']
login_resp = session.post(wiki_url, data={'action':'login','lgname':bot_user,'lgpassword':bot_pass,'lgtoken':login_token,'format':'json'}, headers=headers)
print('Login:', login_resp.json()['login']['result'])

csrf_resp = session.get(wiki_url, params={'action':'query','meta':'tokens','format':'json'}, headers=headers)
csrf_token = csrf_resp.json()['query']['tokens']['csrftoken']

BASE = 'B:/02_GIT CONNECTED/wiki/articles'

# Final 5 with EXACT macron filenames
push_list = [
    (os.path.join(BASE, "Countries/Okaiken/Anj\u014d Motonobu.mediawiki"), "Anjo Motonobu"),
    (os.path.join(BASE, "Countries/Okaiken/Heitar\u014d Seda.mediawiki"), "Heitaro Seda"),
    (os.path.join(BASE, "Countries/Okaiken/K\u014dki Hirota.mediawiki"), "Koki Hirota"),
    (os.path.join(BASE, "Countries/Okaiken/Sh\u014d Konoe.mediawiki"), "Sho Konoe"),
    (os.path.join(BASE, "Countries/Okaiken/Okaiken\u2013Nakamizu relations.mediawiki"), "Okaiken-Nakamizu relations"),
]

success = 0
fail = 0

for i, (full_path, title) in enumerate(push_list):
    if not os.path.exists(full_path):
        print(f"[{i+1}/{len(push_list)}] SKIP: {title} - not found at {full_path}")
        continue

    with open(full_path, 'r', encoding='utf-8') as f:
        content = f.read()

    try:
        edit_resp = session.post(wiki_url, data={
            'action':'edit',
            'title':title,
            'text':content,
            'summary':'Fenia to Shansi rename + content updates via Takeru (Letta Code auto-sync)',
            'bot':True,
            'token':csrf_token,
            'format':'json'
        }, headers=headers, timeout=120)
        result = edit_resp.json()
        if 'edit' in result:
            revid = result['edit'].get('newrevid', result['edit'].get('result', 'nochange'))
            print(f"[{i+1}/{len(push_list)}] OK: {title} - revid {revid} ({len(content)} chars)")
            success += 1
        else:
            print(f"[{i+1}/{len(push_list)}] FAIL: {title} - {result}")
            fail += 1
    except Exception as e:
        print(f"[{i+1}/{len(push_list)}] ERROR: {title} - {e}")
        fail += 1

print(f"\n=== DONE ===")
print(f"Success: {success}, Failed: {fail}")
