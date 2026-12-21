import requests, sys, re
sys.stdout.reconfigure(encoding='utf-8')

url = 'https://talod.miraheze.org/w/api.php'
headers = {"User-Agent": "Takeru-Sync/1.0 (Letta Code auto-sync)"}
params = {
    'action': 'query',
    'titles': 'Miyoshi Line',
    'prop': 'revisions',
    'rvprop': 'content|ids|timestamp|comment',
    'rvlimit': 1,
    'format': 'json'
}
resp = requests.get(url, params=params, headers=headers)
data = resp.json()
pages = data['query']['pages']
for pageid, page in pages.items():
    title = page['title']
    print(f"Title: {title}")
    print(f"Page ID: {pageid}")
    rev = page['revisions'][0]
    revid = rev['revid']
    timestamp = rev['timestamp']
    comment = rev['comment']
    print(f"Revision ID: {revid}")
    print(f"Timestamp: {timestamp}")
    print(f"Comment: {comment}")
    content = rev['*']
    # Check for (M) tags in station names
    m_tags = re.findall(r'\(M\)', content)
    print(f"Number of (M) tags remaining: {len(m_tags)}")
    # Check for key transfer lines
    transfers = [
        'OR Main Line', 'OR Iyo Line', 'OR Iwashi Line', 'OR Okami Loop Line',
        'OR Minato Line', 'Akitetsu Akita Line', 'Sanshi Main Line',
        'Yometsu Main Line', 'Matsubara Electric Railway', 'Matsubara Electric Railway Senri Line',
        'Tokuden Sakae Line', 'Fukukyu Fukushima Line', 'Sugitetsu Main Line',
        'Okaden Toyohama Line'
    ]
    for line in transfers:
        if line in content:
            print(f"  Found transfer: {line}")
    # Check station count
    station_count = len(re.findall(r'\{\{OMSN\|M\|\d+\}\}', content))
    print(f"Station count (OMSN|M|xx): {station_count}")
    # Check color
    if '9370DB' in content:
        print("Color 9370DB: OK")
    else:
        print("Color 9370DB: MISSING!")
