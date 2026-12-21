import sys, json, requests
sys.stdout.reconfigure(encoding='utf-8')

UA = "Takeru-Sync/1.0 (Letta Code auto-sync; contact: carl.sotomil42@gmail.com)"

with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r') as f:
    config = json.load(f)

wiki_url = config['wiki']['url']
bot_user = config['wiki']['bot_username']
bot_pass = config['wiki']['bot_password']

local_path = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\List of busiest stations in Okami.mediawiki'
with open(local_path, 'r', encoding='utf-8') as f:
    local_content = f.read()

article_title = "List of busiest stations in Okami"

S = requests.Session()
S.headers.update({"User-Agent": UA})

# Login
r = S.get(wiki_url, params={"action": "query", "meta": "tokens", "type": "login", "format": "json"})
login_token = r.json()['query']['tokens']['logintoken']
r = S.post(wiki_url, data={"action": "login", "format": "json", "lgname": bot_user, "lgpassword": bot_pass, "lgtoken": login_token})
print(f"Login: {r.json().get('login', {}).get('result', 'unknown')}")

# Check if article exists
r = S.get(wiki_url, params={"action": "query", "format": "json", "prop": "revisions", "titles": article_title, "rvprop": "content|timestamp", "rvlimit": 1})
pages = r.json().get('query', {}).get('pages', {})
page = list(pages.values())[0]
wiki_missing = 'missing' in page
print(f"Article exists: {not wiki_missing}")

# Get edit token
r = S.get(wiki_url, params={"action": "query", "meta": "tokens", "format": "json"})
edit_token = r.json()['query']['tokens']['csrftoken']

# Push
print(f"Pushing '{article_title}' to wiki...")
r = S.post(wiki_url, data={
    "action": "edit", "format": "json",
    "title": article_title,
    "text": local_content,
    "token": edit_token,
    "summary": "Create list of 100 busiest stations in Okami from GIS ridership data (FY2025)",
    "bot": True,
})

result = r.json()
if 'edit' in result and result['edit'].get('result') == 'Success':
    print(f"SUCCESS: rev {result['edit'].get('oldrevid', 'new')} -> {result['edit'].get('newrevid')}")
else:
    print(f"FAILED: {json.dumps(result, indent=2)}")
