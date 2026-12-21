import sys, json, requests; sys.stdout.reconfigure(encoding='utf-8')
UA = 'Takeru-Sync/1.0 (Letta Code auto-sync)'
with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json','r') as f: cfg = json.load(f)
S = requests.Session(); S.headers.update({'User-Agent':UA})
lt = S.get(cfg['wiki']['url'], params={'action':'query','meta':'tokens','type':'login','format':'json'}).json()['query']['tokens']['logintoken']
S.post(cfg['wiki']['url'], data={'action':'login','format':'json','lgname':cfg['wiki']['bot_username'],'lgpassword':cfg['wiki']['bot_password'],'lgtoken':lt})

# Search for Okami Chuo images
r = S.get(cfg['wiki']['url'], params={'action':'query','format':'json','list':'search','srsearch':'Okami Chuo','srnamespace':6,'srlimit':20})
print("=== IMAGES ===")
for result in r.json()['query']['search']:
    print(f"  {result['title']}")

# Check Infobox station template
r = S.get(cfg['wiki']['url'], params={'action':'query','format':'json','prop':'revisions','titles':'Template:Infobox station','rvprop':'content','rvlimit':1})
pages = r.json()['query']['pages']
page = list(pages.values())[0]
if 'missing' in page:
    print("\nTemplate:Infobox station: MISSING")
else:
    content = page['revisions'][0]['*']
    print(f"\nTemplate:Infobox station: EXISTS ({len(content)} chars)")
    # Look for map-related parameters
    import re
    for line in content.split('\n'):
        if 'map' in line.lower() or 'image' in line.lower() or 'location' in line.lower():
            print(f"  {line.strip()[:100]}")

# Check lang-ja template
r = S.get(cfg['wiki']['url'], params={'action':'query','format':'json','prop':'revisions','titles':'Template:Lang-ja','rvprop':'content','rvlimit':1})
pages = r.json()['query']['pages']
page = list(pages.values())[0]
if 'missing' in page:
    print("\nTemplate:Lang-ja: MISSING")
else:
    print(f"\nTemplate:Lang-ja: EXISTS")

# Check lang template
r = S.get(cfg['wiki']['url'], params={'action':'query','format':'json','prop':'revisions','titles':'Template:Lang','rvprop':'content','rvlimit':1})
pages = r.json()['query']['pages']
page = list(pages.values())[0]
if 'missing' in page:
    print("Template:Lang: MISSING")
else:
    content = page['revisions'][0]['*']
    print(f"Template:Lang: EXISTS ({len(content)} chars)")
    print(content[:300])
