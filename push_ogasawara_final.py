"""Push the expanded Ogasawara clan article to the TALOD wiki."""
import json, requests, sys

CONFIG_PATH = r'B:\02_GIT CONNECTED\wiki\sync_config.json'
ARTICLE_PATH = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Ogasawara clan.mediawiki'

with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    config = json.load(f)

with open(ARTICLE_PATH, 'r', encoding='utf-8') as f:
    content = f.read()

print(f'Article length: {len(content)} chars')

api_url = config['wiki']['url']
username = config['wiki']['bot_username']
password = config['wiki']['bot_password']

session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/2.0 (Letta Code)'})

# Get login token
r = session.get(api_url, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
login_token = r.json()['query']['tokens']['logintoken']
print('Got login token')

# Login
r = session.post(api_url, data={
    'action': 'login', 'lgname': username, 'lgpassword': password, 'lgtoken': login_token, 'format': 'json'
})
result = r.json()
if result['login']['result'] != 'Success':
    print('Login failed: ' + str(result['login']))
    sys.exit(1)
print('Logged in as ' + username)

# Get CSRF token
r = session.get(api_url, params={'action': 'query', 'meta': 'tokens', 'format': 'json'})
csrf_token = r.json()['query']['tokens']['csrftoken']
print('Got CSRF token')

# Push the article
summary = ('Expand: Full uncut version - no length cap, all sections expanded '
            'with comprehensive detail from context articles, Mitsukoji '
            'historiography, and complete legacy analysis')
r = session.post(api_url, data={
    'action': 'edit', 'title': 'Ogasawara clan', 'text': content,
    'summary': summary, 'token': csrf_token, 'format': 'json', 'bot': 'true'
})
result = r.json()
if 'error' in result:
    print('ERROR pushing: ' + str(result['error']))
    sys.exit(1)
else:
    edit = result.get('edit', {})
    rev_id = edit.get('newrevid', edit.get('oldrevid', '?'))
    print('Successfully pushed Ogasawara clan to wiki (rev ' + str(rev_id) + ')')
