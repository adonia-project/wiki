import requests, json, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r') as f:
    config = json.load(f)
api_url = config['wiki']['url']
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/1.0'})

r = session.get(api_url, params={'action': 'query', 'prop': 'revisions',
                                  'rvprop': 'content|ids|timestamp',
                                  'titles': 'G1 Climax 2026', 'format': 'json'}, timeout=60)
page = list(r.json()['query']['pages'].values())[0]
rev = page['revisions'][0]
content = rev['*']
print('revid:', rev['revid'], '| timestamp:', rev['timestamp'], '| length:', len(content))

# check See also section
i = content.find('== See also ==')
see_also = content[i:]
links = see_also.count('* [[')
print('See also links:', links)
print('Day 11 in results table:', 'Day 11' in content)
print('Day 9 draw headline:', 'Naruto' in content and 'draw' in content)
