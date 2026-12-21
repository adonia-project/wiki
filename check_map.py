import requests

headers = {'User-Agent': 'Takeru-Sync/1.0 (Okaiken Wiki Project; contact: carl.sotomil42@gmail.com)'}

# Check if the Okaiken article uses the interactive map template
r = requests.get('https://talod.miraheze.org/w/api.php', params={
    'action': 'parse',
    'page': 'Okaiken',
    'prop': 'text',
    'format': 'json'
}, headers=headers)
data = r.json()
if 'parse' in data:
    text = data['parse']['text']['*']
    # Check if it contains the interactive map
    if 'Interactive_Map' in text:
        print("Okaiken article uses the Interactive Map template")
    else:
        print("Okaiken article does NOT use the Interactive Map template")
    # Find all template transclusions
    import re
    templates = re.findall(r'Template:([^|}]+)', text)
    # Filter to ASCII-safe template names
    safe_templates = [t for t in templates if all(ord(c) < 128 for c in t)]
    print(f"\nTemplates found: {safe_templates[:20]}")
else:
    print(f"Error: {data}")

# Also check the Prefectures of Okaiken page
r2 = requests.get('https://talod.miraheze.org/w/api.php', params={
    'action': 'parse',
    'page': 'Prefectures of Okaiken',
    'prop': 'text',
    'format': 'json'
}, headers=headers)
data2 = r2.json()
if 'parse' in data2:
    text2 = data2['parse']['text']['*']
    if 'Interactive_Map' in text2:
        print("\nPrefectures of Okaiken uses the Interactive Map template")
    else:
        print("\nPrefectures of Okaiken does NOT use the Interactive Map template")
    templates2 = re.findall(r'Template:([^|}]+)', text2)
    safe_templates2 = [t for t in templates2 if all(ord(c) < 128 for c in t)]
    print(f"Templates found: {safe_templates2[:20]}")
else:
    print(f"\nPrefectures page error: {data2}")

# Try to get a page that renders the map
# Check Special:WhatLinksHere for the template
r3 = requests.get('https://talod.miraheze.org/w/api.php', params={
    'action': 'query',
    'list': 'embeddedin',
    'eititle': 'Template:Okaiken Interactive Map',
    'eilimit': 10,
    'format': 'json'
}, headers=headers)
data3 = r3.json()
if 'query' in data3:
    pages = data3['query']['embeddedin']
    print(f"\nPages using Template:Okaiken Interactive Map:")
    for p in pages:
        print(f"  {p['title']}")
else:
    print(f"\nError finding backlinks: {data3}")
