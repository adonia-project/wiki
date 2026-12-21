import urllib.request, urllib.parse, json, sys, os
sys.stdout.reconfigure(encoding='utf-8')

# Try without (Okami) suffix
lines = [
    'Nagata_Line',
    'Tedorigawa_Line',
    'Tokuyama_Line',
    'Asahi_Line',
    'Tokushige_Line',
    'Hitotsubashi_Line',
]

for line in lines:
    url = f'https://talod.miraheze.org/w/api.php?action=parse&page={urllib.parse.quote(line)}&prop=wikitext&format=json'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            if 'parse' not in data:
                if 'error' in data:
                    print(f'NOTFOUND: {line} - {data["error"].get("info", "")}')
                continue
            wikitext = data['parse']['wikitext']['*']
            safe_name = line.replace('(', '_').replace(')', '_')
            outpath = os.path.join(os.environ['TEMP'], f'wiki_{safe_name}.txt')
            with open(outpath, 'w', encoding='utf-8') as f:
                f.write(wikitext)
            print(f'OK: {line} -> {outpath} ({len(wikitext)} chars)')
    except Exception as e:
        print(f'FAIL: {line} - {e}')
