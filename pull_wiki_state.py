import json, requests, sys, os

sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r') as f:
    config = json.load(f)

API = 'https://talod.miraheze.org/w/api.php'
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/1.0'})

r = session.get(API, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
logintoken = r.json()['query']['tokens']['logintoken']
r = session.post(API, data={
    'action': 'login', 'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'], 'lgtoken': logintoken, 'format': 'json'
})
print('Login:', r.json()['login']['result'])

# Articles that had redirects overwritten - pull canonical content with macrons
articles = [
    'Kiichirō Hiranuma',
    'Kentaro Tokuyama', 
    'Junichiro Okazaki',
    'Ichirō Hatoyama',
    'Fumio Gotō',
    'Takeo Fukuda',
    'Takaaki Katō',
    'Tago Shōka',
    'Tadahisa Johei',
    'Ryūichi Koyanagi',
    'Reijirō Wakatsuki',
    'Reijirō Masuko',
    'Masazumi Katō',
    'Nakamizu',
    'AFA World Cup',
    'Revolution The Chosen One',
]

# Get content for all articles
titles = '|'.join(articles)
r = session.get(API, params={
    'action': 'query', 'titles': titles,
    'prop': 'revisions', 'rvprop': 'content',
    'rvlimit': 1, 'format': 'json'
}, timeout=60)

pages = r.json()['query']['pages']
for pid, page in pages.items():
    title = page.get('title', 'Unknown')
    if 'revisions' in page:
        content = page['revisions'][0]['*']
        # Check if it's a redirect
        if content.strip().startswith('#REDIRECT') or content.strip().startswith('#redirect'):
            target = content.strip()
            print(f"REDIRECT: {title} -> {target}")
        else:
            # Has real content - check for macrons
            has_macrons = any(c in content for c in 'āīūēōĀĪŪĒŌ')
            has_kanji = any('\u4e00' <= c <= '\u9fff' for c in content)
            print(f"CONTENT: {title} | macrons={has_macrons} | kanji={has_kanji} | size={len(content)}")
    else:
        print(f"MISSING: {title}")
