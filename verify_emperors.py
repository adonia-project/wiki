import re
from collections import Counter

with open(r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Politics\List of Emperors of Okaiken.mediawiki', 'r', encoding='utf-8') as f:
    lines = f.readlines()

seen = {}
violations = []
for line in lines:
    m = re.match(r"\| '''\[\[.+?\|(Emperor|Empress) (.+?)\]\]'''", line)
    if m:
        name = m.group(2)
        if name.startswith('Go-'):
            base = name[3:]
            if base not in seen:
                violations.append(f'Go-{base} appears but no base {base} before it')
        seen[name] = True

if not violations:
    print('ALL GO- NAMES CLEAN - every base name exists before its Go- prefix')
else:
    for v in violations:
        print(v)

# Also check duplicates
names = list(seen.keys())
dupes = {k:v for k,v in Counter(names).items() if v > 1}
if dupes:
    print(f'DUPLICATES: {dupes}')
else:
    print('NO DUPLICATE NAMES')
print(f'Total emperors: {len(names)}')
