import requests
import json

headers = {'User-Agent': 'Takeru-Sync/1.0 (Okaiken Wiki Project; contact: carl.sotomil42@gmail.com)'}

# Get the Image label template source
r = requests.get('https://talod.miraheze.org/w/api.php', params={
    'action': 'query',
    'titles': 'Template:Image_label',
    'prop': 'revisions',
    'rvprop': 'content',
    'format': 'json'
}, headers=headers)
data = r.json()
pages = data.get('query', {}).get('pages', {})
for pid, page in pages.items():
    if 'revisions' in page:
        print("=== Template:Image_label ===")
        print(page['revisions'][0]['*'])
    else:
        print(f"No content for page {pid}")

print("\n\n---\n\n")

# Also get the Image label begin template
r2 = requests.get('https://talod.miraheze.org/w/api.php', params={
    'action': 'query',
    'titles': 'Template:Image_label_begin',
    'prop': 'revisions',
    'rvprop': 'content',
    'format': 'json'
}, headers=headers)
data2 = r2.json()
pages2 = data2.get('query', {}).get('pages', {})
for pid, page in pages2.items():
    if 'revisions' in page:
        print("=== Template:Image_label_begin ===")
        print(page['revisions'][0]['*'])
    else:
        print(f"No content for page {pid}")

print("\n\n---\n\n")

# Also get the Okaiken Interactive Map template
r3 = requests.get('https://talod.miraheze.org/w/api.php', params={
    'action': 'query',
    'titles': 'Template:Okaiken_Interactive_Map',
    'prop': 'revisions',
    'rvprop': 'content',
    'format': 'json'
}, headers=headers)
data3 = r3.json()
pages3 = data3.get('query', {}).get('pages', {})
for pid, page in pages3.items():
    if 'revisions' in page:
        print("=== Template:Okaiken_Interactive_Map ===")
        print(page['revisions'][0]['*'])
    else:
        print(f"No content for page {pid}")
