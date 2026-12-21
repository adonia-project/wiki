"""Check revision history of Anjo Motonobu."""
import urllib.request, urllib.parse, json, sys
sys.stdout.reconfigure(encoding='utf-8')
api_url = 'https://talod.miraheze.org/w/api.php'
params = {'action': 'query', 'prop': 'revisions', 'titles': 'Anjō Motonobu', 'rvprop': 'ids|timestamp|comment|size', 'rvlimit': '10', 'format': 'json'}
url = api_url + '?' + urllib.parse.urlencode(params)
r = json.loads(urllib.request.urlopen(url).read().decode('utf-8'))
pages = r['query']['pages']
for pageid, page in pages.items():
    for rev in page.get('revisions', []):
        c = rev.get('comment', '')[:80]
        print(f"Rev {rev['revid']}: {rev['timestamp']} size={rev['size']} | {c}")
