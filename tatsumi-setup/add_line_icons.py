import sys, os, re
sys.stdout.reconfigure(encoding='utf-8')

articles_dir = r'B:\02_GIT CONNECTED\wiki\articles'

# Map filename to line code
line_codes = {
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

for filename, lc in line_codes.items():
    filepath = os.path.join(articles_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Add line icon to the name field in the infobox
    # Current: | name = Miyoshi Line
    # New: | name = {{OMSN|M|00}} Miyoshi Line
    
    # Find the name field in the infobox
    pattern = r'(\| name = )([^\r\n]+)'
    replacement = rf'\1{{{{OMSN|{lc}|00}}}} \2'
    
    new_content = re.sub(pattern, replacement, content, count=1)
    
    if new_content != content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"  {lc}: Added line icon to name field")
    else:
        print(f"  {lc}: WARNING - could not find name field")

print("\nDone!")
