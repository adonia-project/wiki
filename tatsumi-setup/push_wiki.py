import sys, json, requests
sys.stdout.reconfigure(encoding='utf-8')

UA = "Takeru-Sync/1.0 (Letta Code auto-sync; contact: carl.sotomil42@gmail.com)"

# Load config
with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r') as f:
    config = json.load(f)

wiki_url = config['wiki']['url']
bot_user = config['wiki']['bot_username']
bot_pass = config['wiki']['bot_password']

# Read local file
local_path = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Urban transport in Okami.mediawiki'
with open(local_path, 'r', encoding='utf-8') as f:
    local_content = f.read()

article_title = "Urban transport in Okami"

# Step 1: Login
S = requests.Session()
S.headers.update({"User-Agent": UA})

# Get login token
r = S.get(wiki_url, params={"action": "query", "meta": "tokens", "type": "login", "format": "json"})
login_token = r.json()['query']['tokens']['logintoken']
print(f"Login token obtained")

# Login
r = S.post(wiki_url, data={
    "action": "login",
    "format": "json",
    "lgname": bot_user,
    "lgpassword": bot_pass,
    "lgtoken": login_token,
})
login_result = r.json()
print(f"Login result: {login_result.get('login', {}).get('result', 'unknown')}")

if login_result.get('login', {}).get('result') != 'Success':
    print("Login failed!")
    print(login_result)
    sys.exit(1)

# Step 2: Pull current wiki version
r = S.get(wiki_url, params={
    "action": "query",
    "format": "json",
    "prop": "revisions",
    "titles": article_title,
    "rvprop": "content|timestamp|comment",
    "rvlimit": 1,
})
wiki_data = r.json()
pages = wiki_data.get('query', {}).get('pages', {})
page = list(pages.values())[0]
wiki_missing = 'missing' in page

if wiki_missing:
    print(f"Wiki article '{article_title}' does not exist (will create new)")
    wiki_content = ""
else:
    wiki_content = page['revisions'][0]['*']
    wiki_timestamp = page['revisions'][0]['timestamp']
    wiki_comment = page['revisions'][0].get('comment', '')
    print(f"Wiki article exists (last edited: {wiki_timestamp}, comment: {wiki_comment})")
    print(f"Wiki content length: {len(wiki_content)} chars")
    print(f"Local content length: {len(local_content)} chars")

# Step 3: Compare
if wiki_content == local_content:
    print("\nLocal and wiki are identical. Nothing to push.")
    sys.exit(0)

# Check if the wiki version has content that's NOT in the local version
# (which would mean the wiki was edited after the local file was last synced)
if not wiki_missing and wiki_content:
    # Simple check: does the wiki version have the History section?
    wiki_has_history = "==History==" in wiki_content
    local_has_history = "==History==" in local_content
    wiki_has_nakayama = "Nakayama" in wiki_content
    local_has_nakayama = "Nakayama" in local_content
    print(f"\nWiki has History section: {wiki_has_history}")
    print(f"Local has History section: {local_has_history}")
    print(f"Wiki has Nakayama: {wiki_has_nakayama}")
    print(f"Local has Nakayama: {local_has_nakayama}")

    # If wiki has content that local doesn't (besides our edits), we need to be careful
    # But since we're adding a History section and removing Nakayama, our local version is the intended one
    # Let's check if the wiki has any sections that our local doesn't
    wiki_sections = set()
    for line in wiki_content.split('\n'):
        if line.strip().startswith('==') and not line.strip().startswith('==='):
            wiki_sections.add(line.strip().strip('=').strip())
    local_sections = set()
    for line in local_content.split('\n'):
        if line.strip().startswith('==') and not line.strip().startswith('==='):
            local_sections.add(line.strip().strip('=').strip())
    
    wiki_only = wiki_sections - local_sections
    local_only = local_sections - wiki_sections
    if wiki_only:
        print(f"\nSections only on wiki: {wiki_only}")
    if local_only:
        print(f"Sections only in local: {local_only}")
    if not wiki_only and not local_only:
        print(f"\nSame top-level sections on both")

# Step 4: Get edit token
r = S.get(wiki_url, params={
    "action": "query",
    "meta": "tokens",
    "format": "json",
})
edit_token = r.json()['query']['tokens']['csrftoken']
print(f"\nEdit token obtained")

# Step 5: Push
print(f"\nPushing '{article_title}' to wiki...")
edit_summary = "Expand with History of Okami rail (Matsubara Electric Railway, private railway boom, OR arrival, gauge incompatibility). Remove Nakayama Station incident."

r = S.post(wiki_url, data={
    "action": "edit",
    "format": "json",
    "title": article_title,
    "text": local_content,
    "token": edit_token,
    "summary": edit_summary,
    "bot": True,
})

edit_result = r.json()
if 'edit' in edit_result and edit_result['edit'].get('result') == 'Success':
    print(f"SUCCESS: Article pushed to wiki")
    print(f"Page ID: {edit_result['edit'].get('pageid')}")
    print(f"Old revision: {edit_result['edit'].get('oldrevid')}")
    print(f"New revision: {edit_result['edit'].get('newrevid')}")
    print(f"Edit summary: {edit_summary}")
else:
    print(f"FAILED: {edit_result}")
    print(f"Full response: {json.dumps(edit_result, indent=2)}")
