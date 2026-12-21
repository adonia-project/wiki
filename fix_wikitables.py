import re, os

def convert_wikitable_to_html(wikitable_text):
    """Convert a {| class="wikitable" ... |} block to HTML <table>."""
    lines = wikitable_text.strip().split('\n')
    html_lines = ['<table class="wikitable">']
    for line in lines:
        s = line.strip()
        if s.startswith('{|') or s == '|}':
            continue
        if s == '|-':
            continue
        if s.startswith('!'):
            cells = s.split('!!')
            cells[0] = cells[0].lstrip('!').strip()
            cells = [c.strip() for c in cells]
            html_cells = ''.join(f'<th>{c}</th>' for c in cells)
            html_lines.append(f'<tr>{html_cells}</tr>')
        elif s.startswith('|'):
            cells = s.split('||')
            cells[0] = cells[0].lstrip('|').strip()
            cells = [c.strip() for c in cells]
            html_cells = ''.join(f'<td>{c}</td>' for c in cells)
            html_lines.append(f'<tr>{html_cells}</tr>')
    html_lines.append('</table>')
    return '\n'.join(html_lines)

def fix_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    pattern = r'\{\| class="wikitable"\n.*?\|\}'
    def replacer(m):
        return convert_wikitable_to_html(m.group(0))
    new_content = re.sub(pattern, replacer, content, flags=re.DOTALL)
    if new_content != content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        return True
    return False

files = [
    r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Media\The Okami Times\20 June 2026.mediawiki',
    r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Media\The Okami Times\21 June 2026.mediawiki',
    r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Media\Toyozawa Mainichi\20 June 2026.mediawiki',
    r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Media\Toyozawa Mainichi\21 June 2026.mediawiki',
]

for f in files:
    changed = fix_file(f)
    print(f"{'Fixed' if changed else 'No change'}: {os.path.basename(f)}")
