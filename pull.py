"""Reusable wiki pull script.

Usage:
  python pull.py "Wiki Title" "path/to/file.mediawiki"

Credentials are read from TALOD_BOT_USERNAME / TALOD_BOT_PASSWORD
environment variables if set, otherwise from sync_config.json.

Pulls the live wikitext for the given title and saves it to the local
file, prepending a <!-- WIKI_TITLE: ... --> metadata comment if absent.
"""
import requests, json, sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

WIKI_TITLE_PATTERN = re.compile(r'^<!--\s*WIKI_TITLE:\s*(.+?)\s*-->', re.MULTILINE)

if len(sys.argv) < 3:
    print("Usage: python pull.py \"Wiki Title\" \"path/to/file.mediawiki\"")
    sys.exit(1)

wiki_title = sys.argv[1]
filepath = sys.argv[2]

# Credentials: env vars first, then sync_config.json
bot_username = os.environ.get('TALOD_BOT_USERNAME')
bot_password = os.environ.get('TALOD_BOT_PASSWORD')
with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)
if not bot_username:
    bot_username = config['wiki']['bot_username']
if not bot_password:
    bot_password = config['wiki']['bot_password']

API = config['wiki']['url']
session = requests.Session()
headers = {'User-Agent': 'Takeru-Sync/1.0'}

# Login
r = session.get(API, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'}, headers=headers)
login_token = r.json()['query']['tokens']['logintoken']
r = session.post(API, data={
    'action': 'login', 'lgname': bot_username, 'lgpassword': bot_password,
    'lgtoken': login_token, 'format': 'json'
}, headers=headers)
print('Login:', r.json()['login']['result'])

# Fetch content (with revision metadata for verification)
r = session.get(API, params={
    'action': 'query', 'titles': wiki_title,
    'prop': 'revisions', 'rvprop': 'content|ids|timestamp',
    'rvlimit': 1, 'format': 'json'
}, headers=headers, timeout=60)
data = r.json()

pages = data.get('query', {}).get('pages', {})
content = None
revid = None
for pid, page in pages.items():
    if 'missing' in page:
        print(f"MISSING: {wiki_title} does not exist on the wiki")
        sys.exit(1)
    if 'revisions' in page:
        rev = page['revisions'][0]
        content = rev['*']
        revid = rev.get('revid')

if content is None:
    print(f"FAIL: could not retrieve content for {wiki_title}")
    sys.exit(1)

if content.strip().startswith('#REDIRECT') or content.strip().startswith('#redirect'):
    print(f"FAIL: {wiki_title} is a redirect")
    sys.exit(1)

# Add WIKI_TITLE metadata if not already present
if not WIKI_TITLE_PATTERN.search(content[:500]):
    content = f'<!-- WIKI_TITLE: {wiki_title} -->\n{content}'

with open(filepath, 'w', encoding='utf-8', newline='') as f:
    f.write(content)

print(f"OK: {wiki_title} pulled (revid {revid}, {len(content)} chars) -> {filepath}")