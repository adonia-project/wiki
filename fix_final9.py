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

BASE = 'B:/02_GIT CONNECTED/wiki/articles/Countries/Okaiken'

# (local_filename, macron_wiki_title, non_macron_wiki_title)
fixes = [
    ("Ichiro Hatoyama.mediawiki", "Ichir\u014d Hatoyama", "Ichiro Hatoyama"),
    ("Junichiro Okazaki.mediawiki", "Jun'ichir\u014d Okazaki", "Junichiro Okazaki"),
    ("Kiichiro Hiranuma.mediawiki", "Kiichir\u014d Hiranuma", "Kiichiro Hiranuma"),
    ("Kentaro Tokuyama.mediawiki", "Kentar\u014d Tokuyama", "Kentaro Tokuyama"),
    ("Masazumi Kato.mediawiki", "Masazumi Kat\u014d", "Masazumi Kato"),
    ("Reijiro Masuko.mediawiki", "Reijir\u014d Masuko", "Reijiro Masuko"),
    ("Reijiro Wakatsuki.mediawiki", "Reijir\u014d Wakatsuki", "Reijiro Wakatsuki"),
    ("Ryuichi Koyanagi.mediawiki", "Ry\u016bichi Koyanagi", "Ryuichi Koyanagi"),
    ("Takaaki Kato.mediawiki", "Takaaki Kat\u014d", "Takaaki Kato"),
]

success = 0
for local_fn, macron_title, non_macron_title in fixes:
    full_path = os.path.join(BASE, local_fn)
    with open(full_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Step 1: Push to macron title
    try:
        resp = session.post(wiki_url, data={
            'action':'edit',
            'title':macron_title,
            'text':content,
            'summary':'Update content (Fenia->Shansi rename) via Takeru',
            'bot':True,
            'token':csrf_token,
            'format':'json'
        }, headers=headers, timeout=120)
        result = resp.json()
        if 'edit' in result:
            revid = result['edit'].get('newrevid', result['edit'].get('result', 'nochange'))
            print(f"OK: {macron_title} updated (revid {revid}, {len(content)} chars)")
        else:
            print(f"FAIL: {macron_title}: {result}")
            continue
    except Exception as e:
        print(f"ERROR: {macron_title}: {e}")
        continue

    # Step 2: Turn non-macron title into redirect
    try:
        resp = session.post(wiki_url, data={
            'action':'edit',
            'title':non_macron_title,
            'text':f'#REDIRECT [[{macron_title}]]\n[[Category:Redirects]]',
            'summary':f'Restore redirect to [[{macron_title}]] (macron is canonical)',
            'bot':True,
            'token':csrf_token,
            'format':'json'
        }, headers=headers, timeout=60)
        result = resp.json()
        if 'edit' in result:
            revid = result['edit'].get('newrevid', result['edit'].get('result', 'nochange'))
            print(f"OK: {non_macron_title} -> redirect to {macron_title} (revid {revid})")
            success += 1
        else:
            print(f"FAIL redirect: {non_macron_title}: {result}")
    except Exception as e:
        print(f"ERROR redirect: {non_macron_title}: {e}")

print(f"\n=== DONE ===")
print(f"Fixed: {success}/{len(fixes)}")
