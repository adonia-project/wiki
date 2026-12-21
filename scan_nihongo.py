import re, os, sys

# Force UTF-8 output
sys.stdout.reconfigure(encoding='utf-8')

BASE = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken'
files = [
    os.path.join(BASE, 'NOPW.mediawiki'),
    os.path.join(BASE, 'Cannon Club.mediawiki'),
    os.path.join(BASE, 'People', 'Marcus Vance.mediawiki'),
    os.path.join(BASE, 'Leoni Masua.mediawiki'),
    os.path.join(BASE, 'Professional Wrestling in Okaiken.mediawiki'),
    os.path.join(BASE, 'People', 'KAZUKI (wrestler).mediawiki'),
    os.path.join(BASE, 'People', 'Ryohei Maeda.mediawiki'),
    os.path.join(BASE, 'People', 'Daigo Kuroki.mediawiki'),
    os.path.join(BASE, 'Kuroshio (stable).mediawiki'),
]

pattern = r'\{\{nihongo\|([^|}]+)(?:\|([^|}]*))?(?:\|([^|}]*))?\}\}'

for f in files:
    if not os.path.exists(f):
        continue
    with open(f, 'r', encoding='utf-8') as fh:
        content = fh.read()
    matches = re.findall(pattern, content)
    if matches:
        print(f'\n=== {os.path.basename(f)} ===')
        for m in matches:
            english = m[0].strip()
            japanese = m[1].strip() if m[1] else ''
            romaji = m[2].strip() if m[2] else ''
            print(f'  [{english}] | {japanese} | {romaji}')
