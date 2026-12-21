import requests

# Get the Image label template source
r = requests.get('https://talod.miraheze.org/w/api.php', params={
    'action': 'query',
    'titles': 'Template:Image_label',
    'prop': 'revisions',
    'rvprop': 'content',
    'format': 'json'
})
print(f"Status: {r.status_code}")
print(f"Content-Type: {r.headers.get('content-type')}")
print(f"Text (first 500): {r.text[:500]}")
