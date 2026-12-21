import urllib.request, urllib.parse, json, sys, re
sys.stdout.reconfigure(encoding='utf-8')

# Fetch Tokuyama Hirao Airport and prefecture pages
pages = [
    'Tokuyama_Hirao_Airport',
    'Tokuyama_Itazaki_Airport',
    'Yamagata_Prefecture',
    'Akita_Prefecture',
    'Yonezawa_Prefecture',
    'Fukushima_Prefecture',
    'Tokuyama_Prefecture',
    'Okazaki_Prefecture',
    'Okami_Metropolis',
]

for page in pages:
    url = f'https://talod.miraheze.org/w/api.php?action=parse&page={urllib.parse.quote(page)}&prop=wikitext&format=json'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            if 'parse' in data:
                wt = data['parse']['wikitext']['*']
                # Look for population and passenger data
                print(f"\n=== {page} ({len(wt)} chars) ===")
                for line in wt.split('\n'):
                    lower = line.lower()
                    if any(kw in lower for kw in ['population', 'passenger', 'density', 'capital', 'region', 'stat1', 'stat2', 'stat3', 'stat4']):
                        print(f"  {line.strip()[:200]}")
            else:
                if 'error' in data:
                    print(f"NOTFOUND: {page} - {data['error'].get('info', '')}")
    except Exception as e:
        print(f"FAIL: {page} - {e}")
