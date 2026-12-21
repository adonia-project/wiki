"""Pull articles from wiki and save to local files with WIKI_TITLE metadata."""
import requests, json, sys, io, os, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)

API = config['wiki']['url']
session = requests.Session()
headers = {'User-Agent': 'Takeru-Sync/1.0'}

# Login
r = session.get(API, params={'action':'query','meta':'tokens','type':'login','format':'json'}, headers=headers)
login_token = r.json()['query']['tokens']['logintoken']
r = session.post(API, data={'action':'login','lgname':config['wiki']['bot_username'],'lgpassword':config['wiki']['bot_password'],'lgtoken':login_token,'format':'json'}, headers=headers)
print('Login:', r.json()['login']['result'])

# Map: canonical wiki title (with macrons) -> local file path
articles = {
    'Kiichirō Hiranuma': 'Countries/Okaiken/Kiichiro Hiranuma.mediawiki',
    'Kentarō Tokuyama': 'Countries/Okaiken/Kentaro Tokuyama.mediawiki',
    'Junichirō Okazaki': 'Countries/Okaiken/Junichiro Okazaki.mediawiki',
    'Ichirō Hatoyama': 'Countries/Okaiken/Ichiro Hatoyama.mediawiki',
    'Fumio Gotō': 'Countries/Okaiken/Fumio Goto.mediawiki',
    'Fukuda Takeo': 'Countries/Okaiken/Fukuda Takeo.mediawiki',
    'Katō Takaaki': 'Countries/Okaiken/Takaaki Kato.mediawiki',
    'Tago Shōka': 'Countries/Okaiken/Tago Shoka.mediawiki',
    'Tadahisa Jōhei': 'Countries/Okaiken/Tadahisa Johei.mediawiki',
    'Ryūichi Koyanagi': 'Countries/Okaiken/Ryuichi Koyanagi.mediawiki',
    'Reijirō Wakatsuki': 'Countries/Okaiken/Reijiro Wakatsuki.mediawiki',
    'Reijirō Masuko': 'Countries/Okaiken/Reijiro Masuko.mediawiki',
    'Katō Masazumi': 'Countries/Okaiken/Masazumi Kato.mediawiki',
    'Kōki Hirota': 'Countries/Okaiken/Koki Hirota.mediawiki',
    'Makoto Saitō': 'Countries/Okaiken/Makoto Saito.mediawiki',
    'Heitarō Seda': 'Countries/Okaiken/Heitaro Seda.mediawiki',
    'Kinmochi Saionji': 'Countries/Okaiken/Kinmochi Saionji.mediawiki',
    'Korekiyo Takahashi': 'Countries/Okaiken/Korekiyo Takahashi.mediawiki',
    'Kenzan Mihashi': 'Countries/Okaiken/Kenzan Mihashi.mediawiki',
    'Kiyokazu Abo': 'Countries/Okaiken/Kiyokazu Abo.mediawiki',
}

BASE = 'B:/02_GIT CONNECTED/wiki/articles'
WIKI_TITLE_PATTERN = re.compile(r'^<!--\s*WIKI_TITLE:\s*(.+?)\s*-->', re.MULTILINE)

success = 0
fail = 0

for wiki_title, rel_path in articles.items():
    local_path = os.path.join(BASE, rel_path)
    if not os.path.exists(local_path):
        print(f"SKIP: {wiki_title} - file not found")
        continue

    # Get content from wiki with retry
    for attempt in range(3):
        try:
            r = session.get(API, params={
                'action': 'query', 'titles': wiki_title,
                'prop': 'revisions', 'rvprop': 'content',
                'rvlimit': 1, 'format': 'json'
            }, headers=headers, timeout=30)
            data = r.json()
            break
        except Exception as e:
            print(f"  Retry {attempt+1}: {wiki_title} - {e}")
            time.sleep(2)
    else:
        print(f"FAIL: {wiki_title} - API error after 3 retries")
        fail += 1
        continue

    pages = data.get('query', {}).get('pages', {})
    content = None
    for pid, page in pages.items():
        if 'revisions' in page and 'missing' not in page:
            content = page['revisions'][0]['*']
    
    if content is None:
        print(f"FAIL: {wiki_title} - not found on wiki")
        fail += 1
        continue

    if content.strip().startswith('#REDIRECT') or content.strip().startswith('#redirect'):
        print(f"SKIP: {wiki_title} - is a redirect")
        continue

    # Add WIKI_TITLE metadata if not already present
    if not WIKI_TITLE_PATTERN.search(content[:500]):
        content = f'<!-- WIKI_TITLE: {wiki_title} -->\n{content}'

    with open(local_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"OK: {wiki_title} ({len(content)} chars)")
    success += 1
    time.sleep(1)

print(f"\n=== DONE ===")
print(f"Success: {success}")
print(f"Failed: {fail}")
