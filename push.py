"""Reusable wiki push script.

Usage:
  python push.py "Wiki Title" "path/to/file.mediawiki" [edit_summary]
  python push.py "path/to/file.mediawiki" [edit_summary]

If only a filepath is given (no title), the script reads the file and looks for
a <!-- WIKI_TITLE: ... --> metadata comment at the top. If found, it uses that
as the wiki title. If not found, it derives the title from the filename
(without the .mediawiki extension).

This allows files with safe filenames (no macrons/special chars) to push to
the correct canonical wiki title (with macrons).

Example article with metadata:
  <!-- WIKI_TITLE: Kiichirō Hiranuma -->
  {{Short description|...}}
  ...
"""
import requests, json, sys, io, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

WIKI_TITLE_PATTERN = re.compile(r'^<!--\s*WIKI_TITLE:\s*(.+?)\s*-->', re.MULTILINE)

def extract_wiki_title(content, filepath):
    """Extract wiki title from content metadata, or fall back to filename."""
    match = WIKI_TITLE_PATTERN.search(content[:500])  # Only check first 500 chars
    if match:
        return match.group(1).strip()
    # Fall back: derive from filename
    basename = os.path.basename(filepath)
    title, _ = os.path.splitext(basename)
    return title

# Parse arguments
if len(sys.argv) < 2:
    print("Usage: python push.py \"Wiki Title\" \"path/to/file.mediawiki\" [edit_summary]")
    print("       python push.py \"path/to/file.mediawiki\" [edit_summary]")
    sys.exit(1)

# Determine if first arg is a title or a filepath
arg1 = sys.argv[1]
if arg1.endswith('.mediawiki') or not os.path.exists(os.path.join('B:/02_GIT CONNECTED/wiki/articles', arg1 if not os.path.isabs(arg1) else '')):
    # Could be either - check if it looks like a file path
    if os.path.isabs(arg1) or arg1.endswith('.mediawiki'):
        # First arg is a filepath
        filepath = arg1
        summary = sys.argv[2] if len(sys.argv) > 2 else 'Updated via Takeru (Letta Code auto-sync)'
        title = None  # Will be extracted from file
    else:
        # First arg is a wiki title
        title = arg1
        filepath = sys.argv[2]
        summary = sys.argv[3] if len(sys.argv) > 3 else 'Updated via Takeru (Letta Code auto-sync)'
else:
    # First arg is a wiki title
    title = arg1
    filepath = sys.argv[2]
    summary = sys.argv[3] if len(sys.argv) > 3 else 'Updated via Takeru (Letta Code auto-sync)'

# Read file
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# Extract title from content if not provided
if title is None:
    title = extract_wiki_title(content, filepath)
    print(f"Title from file: {title}")

# Login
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

# Push
resp = session.post(wiki_url, data={
    'action':'edit','title':title,'text':content,
    'summary':summary,'bot':True,'token':csrf_token,'format':'json'
}, headers=headers, timeout=180)
result = resp.json()
if 'edit' in result:
    revid = result['edit'].get('newrevid', result['edit'].get('result', '?'))
    print(f'OK: {title} pushed (revid {revid}, {len(content)} chars)')
else:
    print(f'FAIL: {result}')
