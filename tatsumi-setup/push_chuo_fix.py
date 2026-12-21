import sys, json, requests; sys.stdout.reconfigure(encoding='utf-8')

UA = "Takeru-Sync/1.0 (Letta Code auto-sync; contact: carl.sotomil42@gmail.com)"
with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r') as f:
    cfg = json.load(f)
wiki_url = cfg['wiki']['url']

S = requests.Session()
S.headers.update({"User-Agent": UA})
lt = S.get(wiki_url, params={"action":"query","meta":"tokens","type":"login","format":"json"}).json()['query']['tokens']['logintoken']
S.post(wiki_url, data={"action":"login","format":"json","lgname":cfg['wiki']['bot_username'],"lgpassword":cfg['wiki']['bot_password'],"lgtoken":lt})
et = S.get(wiki_url, params={"action":"query","meta":"tokens","format":"json"}).json()['query']['tokens']['csrftoken']

def push(title, text, summary):
    r = S.post(wiki_url, data={"action":"edit","format":"json","title":title,"text":text,"token":et,"summary":summary,"bot":True}).json()
    if 'edit' in r and r['edit'].get('result')=='Success':
        print(f"  {title}: rev {r['edit'].get('newrevid')}")
    else:
        print(f"  {title}: FAILED - {json.dumps(r)[:200]}")

# 1. Push jpfm template from file
with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\jpfm_template.txt', 'r', encoding='utf-8') as f:
    jpfm = f.read()
print("Pushing jpfm template...")
push("Template:Jpfm", jpfm, "Create jpfm (Japanese platform format) template from Wikipedia")

# 2. Push article from file
with open(r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Okami Chuo Station.mediawiki', 'r', encoding='utf-8') as f:
    article = f.read()
print("\nPushing Okami Chuo Station article...")
push("Okami Chuo Station", article, "Fix: location map in infobox, 3 Shinkansen island platforms (Shinagawa/Toyozawa), jpfm platform tables, expanded history")
