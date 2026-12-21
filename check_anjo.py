"""Fetch current Anjō Motonobu from wiki, compare with local, merge, and push."""
import urllib.request, urllib.parse, json, sys
from http.cookiejar import CookieJar
sys.stdout.reconfigure(encoding='utf-8')
api_url = 'https://talod.miraheze.org/w/api.php'
cookie_jar = CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookie_jar))
opener.addheaders = [('User-Agent', 'Takeru-Sync/2.0')]
def api_get(p):
    p['format'] = 'json'; url = api_url + '?' + urllib.parse.urlencode(p)
    return json.loads(opener.open(url).read().decode('utf-8'))

# Get current wiki version
r = api_get({'action': 'parse', 'page': 'Anjō Motonobu', 'prop': 'wikitext'})
wiki_text = r['parse']['wikitext']['*']
wiki_rev = r['parse'].get('revid', 'unknown')

# Get local version
with open(r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Anjō Motonobu.mediawiki', 'r', encoding='utf-8') as f:
    local_text = f.read()

print(f"Wiki version rev: {wiki_rev}")
print(f"Wiki version length: {len(wiki_text)} chars")
print(f"Local version length: {len(local_text)} chars")

# Check if the wiki has content we're missing
# Look for the Invasion of Sanzu section in wiki
if 'Invasion of Sanzu' in wiki_text:
    print("Wiki already has 'Invasion of Sanzu' section")
else:
    print("Wiki does NOT have 'Invasion of Sanzu' section")

if 'Invasion of Yagikoshu' in wiki_text:
    print("Wiki still has 'Invasion of Yagikoshu' section (old version)")
else:
    print("Wiki does NOT have 'Invasion of Yagikoshu' section")

# Save wiki version for comparison
with open(r'B:\02_GIT CONNECTED\wiki\anjo_wiki_version.txt', 'w', encoding='utf-8') as f:
    f.write(wiki_text)
print("Saved wiki version to anjo_wiki_version.txt")

# Show diff summary - find sections in wiki that aren't in local
import re
wiki_sections = re.findall(r'==[^=].*?==', wiki_text)
local_sections = re.findall(r'==[^=].*?==', local_text)
print(f"\nWiki sections: {wiki_sections}")
print(f"\nLocal sections: {local_sections}")
