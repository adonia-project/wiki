import urllib.request, json, sys, os
sys.stdout.reconfigure(encoding='utf-8')

lines = ['Nagata_Line_(Okami)', 'Hitotsubashi_Line', 'Chuo_Line_(Okami)', 
         'Tedorigawa_Line_(Okami)', 'Shitayanagi_Line', 'Tokuyama_Line_(Okami)', 'Imaichi_Line']

for line in lines:
    url = f'https://talod.miraheze.org/w/api.php?action=parse&page={line}&prop=wikitext&format=json'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            wikitext = data['parse']['wikitext']['*']
            safe_name = line.replace('(', '_').replace(')', '_')
            outpath = os.path.join(os.environ['TEMP'], f'wiki_{safe_name}.txt')
            with open(outpath, 'w', encoding='utf-8') as f:
                f.write(wikitext)
            print(f'OK: {line} -> {outpath} ({len(wikitext)} chars)')
    except Exception as e:
        print(f'FAIL: {line} - {e}')
