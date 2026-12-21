import os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

BASE = 'B:/02_GIT CONNECTED/wiki/articles/Countries/Okaiken'
targets = [
    'Ichiro Hatoyama', 'Junichiro Okazaki', 'Kiichiro Hiranuma',
    'Kentaro Tokuyama', 'Masazumi Kato', 'Reijiro Masuko',
    'Reijiro Wakatsuki', 'Ryuichi Koyanagi', 'Takaaki Kato'
]

def normalize(s):
    return s.replace(' ', '').replace('\u014d', 'o').replace('\u016b', 'u').replace('\u2019', "'").replace('.mediawiki', '').lower()

for f in os.listdir(BASE):
    fn = normalize(f)
    for t in targets:
        tn = normalize(t)
        if tn in fn or fn in tn:
            sz = os.path.getsize(os.path.join(BASE, f))
            print(f'{f} -> {sz} bytes  (matched: {t})')
