import re, os, sys
sys.stdout.reconfigure(encoding='utf-8')

articles_dir = r'B:\02_GIT CONNECTED\wiki\articles'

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

for filename, lc in line_files.items():
    filepath = os.path.join(articles_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace station numbers: | M01 || -> | {{OMSN|M|01}} ||
    # Pattern: | LINECODE## ||  where ## is zero-padded number
    pattern = rf'\| {lc}(\d{{2}}) \|\|'
    
    def replace_station_num(match):
        seq = match.group(1)
        return f'| {{{{OMSN|{lc}|{seq}}}}} ||'
    
    new_content = re.sub(pattern, replace_station_num, content)
    
    if new_content != content:
        count = len(re.findall(pattern, content))
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"  {lc}: Replaced {count} station numbers with OMSN icons")
    else:
        print(f"  {lc}: No station numbers found to replace")

print("\nDone!")
