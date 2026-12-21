"""Shared wiki push script for subagents. Usage: python wiki_push.py "Article Title" "path/to/file.mediawiki" "edit summary"
Or import and call push(title, filepath, summary)."""
import urllib.request, urllib.parse, json, sys
from http.cookiejar import CookieJar
from wiki_ignore import is_ignored

import os
# Credentials come from the git-ignored sync_config.json (or env vars); never hard-code them.
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sync_config.json'), encoding='utf-8') as _f:
    _wiki = json.load(_f)['wiki']
API_URL = os.environ.get('TALOD_API_URL') or _wiki['url']
LOGIN = os.environ.get('TALOD_BOT_USER') or _wiki['bot_username']
PASSWORD = os.environ.get('TALOD_BOT_PASSWORD') or _wiki['bot_password']

def get_session():
    jar = CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    opener.addheaders = [('User-Agent', 'Takeru-Sync/2.0')]
    def api_get(p):
        p['format'] = 'json'; url = API_URL + '?' + urllib.parse.urlencode(p)
        return json.loads(opener.open(url).read().decode('utf-8'))
    def api_post(p):
        p['format'] = 'json'; data = urllib.parse.urlencode(p).encode('utf-8')
        return json.loads(opener.open(API_URL, data=data).read().decode('utf-8'))
    lt = api_get({'action': 'query', 'meta': 'tokens', 'type': 'login'})['query']['tokens']['logintoken']
    r = api_post({'action': 'login', 'lgname': LOGIN, 'lgpassword': PASSWORD, 'lgtoken': lt})
    assert r['login']['result'] == 'Success', f"Login failed: {r}"
    ct = api_get({'action': 'query', 'meta': 'tokens'})['query']['tokens']['csrftoken']
    return api_post, ct

def push(title, filepath, summary, allow_protected=False):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    reason = is_ignored(title, filepath, content)
    if reason and not allow_protected:
        print(f"FLAG: not pushed. {title}: {reason}. Ask the user first; then add --allow-protected.")
        return None
    api_post, ct = get_session()
    r = api_post({'action': 'edit', 'title': title, 'text': content, 'summary': summary, 'token': ct, 'bot': '1'})
    result = r.get('edit', {}).get('result', '?')
    revid = r.get('edit', {}).get('newrevid', '?')
    print(f"{title}: {result} rev {revid}")
    return r

if __name__ == '__main__':
    if len(sys.argv) >= 4:
        r = push(sys.argv[1], sys.argv[2], sys.argv[3], '--allow-protected' in sys.argv[4:])
        sys.exit(0 if r else 2)
    else:
        print("Usage: python wiki_push.py 'Article Title' 'path/to/file.mediawiki' 'edit summary'")
