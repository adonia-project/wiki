import re, os, sys
sys.stdout.reconfigure(encoding='utf-8')

articles_dir = r'B:\02_GIT CONNECTED\wiki\articles'

# Map line codes to their wiki article titles
line_articles = {
    'M': '[[Miyoshi Line]]',
    'T': '[[Tozai Line (Okami)|Tozai Line]]',
    'A': '[[Asahi Line]]',
    'C': '[[Chūō Line (Okami)|Chūō Line]]',
    'B': '[[Nanboku Line (Okami)|Nanboku Line]]',
    'K': '[[Tokuyama Line (Okami Metro)|Tokuyama Line]]',
    'N': '[[Nagata Line]]',
    'I': '[[Imaichi Line]]',
    'S': '[[Shitayanagi Line]]',
    'D': '[[Tedorigawa Line]]',
    'H': '[[Hitotsubashi Line]]',
    'G': '[[Tokushige Line]]',
    'P': '[[Nankō Port Town Line]]',
}

line_files = {
    'Miyoshi Line.mediawiki': 'M',
    'Tozai Line (Okami).mediawiki': 'T',
    'Asahi Line.mediawiki': 'A',
    'Chūō Line (Okami).mediawiki': 'C',
    'Nanboku Line (Okami).mediawiki': 'B',
    'Tokuyama Line (Okami Metro).mediawiki': 'K',
    'Nagata Line.mediawiki': 'N',
    'Imaichi Line.mediawiki': 'I',
    'Shitayanagi Line.mediawiki': 'S',
    'Tedorigawa Line.mediawiki': 'D',
    'Hitotsubashi Line.mediawiki': 'H',
    'Tokushige Line.mediawiki': 'G',
    'Nankō Port Town Line.mediawiki': 'P',
}

# Pattern: {{OMSN|X|NN}} [[Station Name (X)]] or {{OMSN|X|NN}} [[Station Name]]
# Replace [[Station Name (X)]] or [[Station Name]] with the line article link
pattern = r'\{\{OMSN\|([A-Z])\|\d{2}\}\}\s*\[\[[^\]]+\]\]'

def replace_interchange_link(match):
    full = match.group(0)
    line_code = match.group(1)
    if line_code in line_articles:
        # Keep the OMSN icon, replace the station link with the line article link
        omsn = match.group(0).split(']]')[0].split('}}')[0] + '}}'
        return omsn + ' ' + line_articles[line_code]
    return full

for filename, lc in line_files.items():
    filepath = os.path.join(articles_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    new_content = re.sub(pattern, replace_interchange_link, content)
    
    if new_content != content:
        count = len(re.findall(pattern, content))
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"  {lc}: Fixed {count} interchange links -> line articles")
    else:
        print(f"  {lc}: No interchange links found")

print("\nDone!")
