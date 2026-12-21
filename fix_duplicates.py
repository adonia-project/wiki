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

BASE = 'B:/02_GIT CONNECTED/wiki/articles'

# These are the articles where the MACRON title is the canonical article on the wiki,
# and the NON-MACRON title was a redirect that I accidentally overwrote with full content.
# I need to:
# 1. Push the latest content to the MACRON title
# 2. Turn the NON-MACRON title back into a redirect

fixes = [
    # (local_file, macron_wiki_title, non_macron_wiki_title)
    ("Countries/Okaiken/Anj\u014d Motonobu.mediawiki", "Anj\u014d Motonobu", "Anjo Motonobu"),
    ("Countries/Okaiken/Heitar\u014d Seda.mediawiki", "Heitar\u014d Seda", "Heitaro Seda"),
    ("Countries/Okaiken/K\u014dki Hirota.mediawiki", "K\u014dki Hirota", "Koki Hirota"),
    ("Countries/Okaiken/Sh\u014d Konoe.mediawiki", "Sh\u014d Konoe", "Sho Konoe"),
    ("Countries/Okaiken/Ichir\u014d Hatoyama.mediawiki", "Ichir\u014d Hatoyama", "Ichiro Hatoyama"),
    ("Countries/Okaiken/Jun'ichir\u014d Okazaki.mediawiki", "Jun'ichir\u014d Okazaki", "Junichiro Okazaki"),
    ("Countries/Okaiken/Kiichir\u014d Hiranuma.mediawiki", "Kiichir\u014d Hiranuma", "Kiichiro Hiranuma"),
    ("Countries/Okaiken/Kentar\u014d Tokuyama.mediawiki", "Kentar\u014d Tokuyama", "Kentaro Tokuyama"),
    ("Countries/Okaiken/Masazumi Kat\u014d.mediawiki", "Masazumi Kat\u014d", "Masazumi Kato"),
    ("Countries/Okaiken/Reijir\u014d Masuko.mediawiki", "Reijir\u014d Masuko", "Reijiro Masuko"),
    ("Countries/Okaiken/Reijir\u014d Wakatsuki.mediawiki", "Reijir\u014d Wakatsuki", "Reijiro Wakatsuki"),
    ("Countries/Okaiken/Ry\u016bichi Koyanagi.mediawiki", "Ry\u016bichi Koyanagi", "Ryuichi Koyanagi"),
    ("Countries/Okaiken/Tadahisa J\u014dhei.mediawiki", "Tadahisa J\u014dhei", "Tadahisa Johei"),
    ("Countries/Okaiken/Tago Sh\u014dka.mediawiki", "Tago Sh\u014dka", "Tago Shoka"),
    ("Countries/Okaiken/Takaaki Kat\u014d.mediawiki", "Takaaki Kat\u014d", "Takaaki Kato"),
    ("Countries/Okaiken/Fumio Got\u014d.mediawiki", "Fumio Got\u014d", "Fumio Goto"),
]

success = 0
fail = 0

for local_rel, macron_title, non_macron_title in fixes:
    full_path = os.path.join(BASE, local_rel)
    if not os.path.exists(full_path):
        print(f"SKIP: {macron_title} - local file not found: {full_path}")
        continue

    with open(full_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Step 1: Push content to the MACRON title (canonical article)
    try:
        resp = session.post(wiki_url, data={
            'action':'edit',
            'title':macron_title,
            'text':content,
            'summary':f'Update content (Fenia->Shansi rename) via Takeru',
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
            fail += 1
            continue
    except Exception as e:
        print(f"ERROR: {macron_title}: {e}")
        fail += 1
        continue

    # Step 2: Turn NON-MACRON title into a redirect to the macron title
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
print(f"Fixed: {success}, Failed: {fail}")
