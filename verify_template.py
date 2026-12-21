import urllib.request, json, sys, re
sys.stdout.reconfigure(encoding='utf-8')
url = 'https://talod.miraheze.org/w/api.php?action=parse&page=Template:Emperors_of_Okaiken&prop=wikitext&format=json'
req = urllib.request.Request(url, headers={'User-Agent': 'Takeru-Sync/1.0'})
resp = urllib.request.urlopen(req)
data = json.loads(resp.read().decode('utf-8'))
wikitext = data['parse']['wikitext']['*']
# Count all emperor links (regular + bold)
regular = re.findall(r'^\* \[\[', wikitext, re.MULTILINE)
bold = re.findall(r"^\* '''\[\[", wikitext, re.MULTILINE)
print(f'Regular links: {len(regular)}')
print(f'Bold links (current emperor): {len(bold)}')
print(f'Total: {len(regular) + len(bold)}')

# Verify all key renames
for name in ['En\u02bcy\u016bin', 'Go-En\u02bcy\u016bin', 'Kakunin', 'Sh\u014dkaku', 'K\u014drin', 'Kensh\u014d', 'Go-Kensh\u014d', 'Go-K\u014drin', 'Fukakusa', 'Komatsu', 'Kashiwabara', 'Kasuga', 'Sakuraba', 'K\u014dtei', 'Tsukuba']:
    found = name in wikitext
    status = 'OK' if found else 'MISSING'
    print(f'  {status}: {name}')

# Verify old names are gone
for name in ['Horikawa I', 'Juntoku I', 'Chukyo I', 'Go-Horikawa I', 'Shijo I', 'Ogimachi I', 'Go-Fukakusa', 'Go-Komatsu', 'Go-Kashiwabara', 'Go-Nara', 'Go-Ogimachi', 'Go-Shijo']:
    found = name in wikitext
    status = 'STILL PRESENT' if found else 'Removed OK'
    print(f'  {status}: {name}')
