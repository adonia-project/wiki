import urllib.request, urllib.parse, json, sys, os, re
sys.stdout.reconfigure(encoding='utf-8')

# Fetch airport wiki pages
airports = ['Okami-Tobu_Airport', 'Tokuyama_Hirao_Airport', 'Okami-Tobu_International_Airport']
for page in airports:
    url = f'https://talod.miraheze.org/w/api.php?action=parse&page={urllib.parse.quote(page)}&prop=wikitext&format=json'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            if 'parse' in data:
                wt = data['parse']['wikitext']['*']
                print(f"=== {page} ({len(wt)} chars) ===")
                # Look for passenger numbers, statistics, infobox
                for line in wt.split('\n'):
                    lower = line.lower()
                    if any(kw in lower for kw in ['passenger', 'traffic', 'annual', 'daily', 'ridership', 'passeng', 'total', 'enplanements', 'boarding', '人次', '旅客', '搭乗']):
                        print(f"  {line.strip()[:200]}")
                # Also look for infobox stats
                if 'infobox' in lower or 'statistics' in lower:
                    print(f"  [Has infobox/statistics section]")
                # Print first 2000 chars to see structure
                print(f"\n  --- First 2000 chars ---")
                print(wt[:2000])
                print()
            else:
                if 'error' in data:
                    print(f"NOTFOUND: {page} - {data['error'].get('info', '')}")
    except Exception as e:
        print(f"FAIL: {page} - {e}")
