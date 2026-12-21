import os, sys, re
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

for f in files:
    if not os.path.exists(f):
        continue
    with open(f, 'r', encoding='utf-8') as fh:
        content = fh.read()

    # Find all [[File: or [[Image: references
    file_refs = re.findall(r'\[\[(?:File|Image):[^\]]+\]\]', content)
    if not file_refs:
        continue

    print(f'\n=== {os.path.basename(f)} ===')

    # Check if any are inside infobox templates
    # Find infobox blocks
    infobox_starts = [m.start() for m in re.finditer(r'\{\{Infobox', content)]
    for start in infobox_starts:
        # Find the matching closing }}
        depth = 0
        pos = start
        while pos < len(content):
            if content[pos:pos+2] == '{{':
                depth += 1
                pos += 2
            elif content[pos:pos+2] == '}}':
                depth -= 1
                pos += 2
                if depth == 0:
                    break
            else:
                pos += 1
        infobox_block = content[start:pos]

        # Check for [[File: or [[Image: inside the infobox
        inner_files = re.findall(r'\[\[(?:File|Image):[^\]]+\]\]', infobox_block)
        if inner_files:
            print(f'  INSIDE INFOBOX:')
            for ref in inner_files:
                print(f'    {ref}')

    # Also show all [[File: references with their line numbers
    lines = content.split('\n')
    for i, line in enumerate(lines, 1):
        if '[[File:' in line or '[[Image:' in line:
            print(f'  Line {i}: {line.strip()[:120]}')
