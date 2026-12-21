import re, sys
sys.stdout.reconfigure(encoding='utf-8')

with open("B:/02_GIT CONNECTED/wiki/live_List_of_Prime_Ministers_of_Okaiken.mediawiki", "r", encoding="utf-8") as f:
    text = f.read()

ids = re.findall(r'id=["\']([^"\']+)["\']', text)
print("Found IDs:", ids)

spans = re.findall(r'<span[^>]+>', text)
print("Found spans count:", len(spans))
for s in spans[:10]:
    print("  ", s)
