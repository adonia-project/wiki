import sys, re, os, requests, json
sys.stdout.reconfigure(encoding='utf-8')

articles_dir = r'B:\02_GIT CONNECTED\wiki\articles'

# Fix kanji in the wiki article files
fixes = {
    'Imaichi Line.mediawiki': [('貴船町', '岡見東部空港（第2ターミナル）')],
    'Chūō Line (Okami).mediawiki': [('楽庵町', '市役所前')],
    'Tedorigawa Line.mediawiki': [('暁町', '芝公園')],
    'Tozai Line (Okami).mediawiki': [('南鳳', '鳳')],  # T52 Otori only — but careful, Minami Otori also has 南鳳
}

# For the Tozai fix, we need to be careful — only fix the Otori station (T52), not Minami Otori (T53)
# Let's do a targeted replacement in the table row

for filename, replacements in fixes.items():
    filepath = os.path.join(articles_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    for old_jp, new_jp in replacements:
        if filename == 'Tozai Line (Okami).mediawiki':
            # Only replace the first occurrence (T52 Otori), not T53 Minami Otori
            # T52 row: | {{OMSN|T|52}} || Otori || 南鳳 || Minato ||
            # T53 row: | {{OMSN|T|53}} || Minami Otori || 南鳳 || Minato ||
            content = content.replace('{{OMSN|T|52}} || Otori || 南鳳', '{{OMSN|T|52}} || Otori || 鳳')
        else:
            content = content.replace(old_jp, new_jp)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"  Fixed: {filename}")

# Now push all 13 articles
CONFIG_PATH = r'B:\02_GIT CONNECTED\wiki\sync_config.json'
with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    config = json.load(f)

api_url = config['wiki']['url']
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/2.0 (Letta Code)'})

r = session.get(api_url, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
token = r.json()['query']['tokens']['logintoken']
r = session.post(api_url, data={
    'action': 'login', 'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'], 'lgtoken': token, 'format': 'json'
})
print(f"\nLogged in: {r.json()['login']['result']}")

r = session.get(api_url, params={'action': 'query', 'meta': 'tokens', 'format': 'json'})
csrf = r.json()['query']['tokens']['csrftoken']

# Only push the 4 affected articles
push_articles = [
    ('Imaichi Line', 'Imaichi Line.mediawiki'),
    ('Chūō Line (Okami)', 'Chūō Line (Okami).mediawiki'),
    ('Tedorigawa Line', 'Tedorigawa Line.mediawiki'),
    ('Tozai Line (Okami)', 'Tozai Line (Okami).mediawiki'),
]

for title, filename in push_articles:
    filepath = os.path.join(articles_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    r = session.post(api_url, data={
        'action': 'edit', 'title': title, 'text': content,
        'summary': 'Fixed kanji: I02 Airport Terminal 2, C20 City Hall, D18 Shiba Park, T52 Otori',
        'token': csrf, 'format': 'json', 'bot': 'true'
    })
    result = r.json()
    if 'error' in result:
        print(f"  ERROR: {title}: {result['error'].get('info', '?')}")
    else:
        rev = result['edit'].get('newrevid', result['edit'].get('revid', '?'))
        print(f"  Pushed: {title} (rev {rev})")

print("Done!")
