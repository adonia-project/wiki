import urllib.request, urllib.parse, json, sys, os
sys.stdout.reconfigure(encoding='utf-8')

lines = [
    'Nagata_Line_(Okami)',
    'Hitotsubashi_Line',
    'Ch%C5%AB%C5%8D_Line_(Okami)',  # Chuo Line
    'Tedorigawa_Line_(Okami)',
    'Shitayanagi_Line',
    'Tokuyama_Line_(Okami)',
    'Imaichi_Line',
    'Asahi_Line_(Okami)',
    'Nanboku_Line_(Okami)',
    'Miyoshi_Line',
    'Tokushige_Line_(Okami)',
    'Tozai_Line_(Okami)',
    'Nank%C5%8D_Port_Town_Line',
    'Nagata_Line',
]

for line in lines:
    page = urllib.parse.unquote(line)
    url = f'https://talod.miraheze.org/w/api.php?action=parse&page={urllib.parse.quote(page)}&prop=wikitext&format=json'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            if 'parse' not in data:
                print(f'NOPARSE: {page} - {list(data.keys())}')
                if 'error' in data:
                    print(f'  error: {data["error"].get("info", "")}')
                continue
            wikitext = data['parse']['wikitext']['*']
            safe_name = page.replace('(', '_').replace(')', '_').replace('/', '_')
            outpath = os.path.join(os.environ['TEMP'], f'wiki_{safe_name}.txt')
            with open(outpath, 'w', encoding='utf-8') as f:
                f.write(wikitext)
            print(f'OK: {page} -> {outpath} ({len(wikitext)} chars)')
    except Exception as e:
        print(f'FAIL: {page} - {e}')
