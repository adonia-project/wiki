import requests, json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

wiki_url = config['wiki']['url']

session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/1.0 (Letta Code)'})

# Get page content
params = {
    'action': 'query',
    'titles': 'Hitotsubashi Line',
    'prop': 'revisions',
    'rvprop': 'content',
    'rvlimit': '1',
    'format': 'json'
}
resp = session.get(wiki_url, params=params)
data = resp.json()
pages = data['query']['pages']
for page_id, page_data in pages.items():
    content = page_data['revisions'][0]['*']
    # Print the table section
    lines = content.split('\n')
    in_table = False
    for line in lines:
        if '{| class="wikitable' in line:
            in_table = True
        if in_table:
            print(line)
        if in_table and line.strip() == '|}':
            in_table = False
            break
