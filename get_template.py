import requests

# Get the Image label template source
r = requests.get('https://talod.miraheze.org/w/api.php', params={
    'action': 'query',
    'titles': 'Template:Image_label',
    'prop': 'revisions',
    'rvprop': 'content',
    'format': 'json'
})
data = r.json()
pages = data.get('query', {}).get('pages', {})
for pid, page in pages.items():
    if 'revisions' in page:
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
})
data2 = r2.json()
pages2 = data2.get('query', {}).get('pages', {})
for pid, page in pages2.items():
    if 'revisions' in page:
        print(page['revisions'][0]['*'])
    else:
        print(f"No content for page {pid}")
