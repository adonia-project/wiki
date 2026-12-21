import re, os, sys
sys.stdout.reconfigure(encoding='utf-8')

articles_dir = r'B:\02_GIT CONNECTED\wiki\articles'

line_files = {
    'Miyoshi Line.mediawiki': ('M', '#9370DB', 'Lavender'),
    'Tozai Line (Okami).mediawiki': ('T', '#f4a460', 'Orange'),
    'Asahi Line.mediawiki': ('A', '#32cd32', 'Lime Green'),
    'Chūō Line (Okami).mediawiki': ('C', '#009e60', 'Green'),
    'Nanboku Line (Okami).mediawiki': ('B', '#4169E1', 'Blue'),
    'Tokuyama Line (Okami Metro).mediawiki': ('K', '#910f91', 'Purple'),
    'Nagata Line.mediawiki': ('N', '#ff0099', 'Pink'),
    'Imaichi Line.mediawiki': ('I', '#d46f09', 'Light Brown'),
    'Shitayanagi Line.mediawiki': ('S', '#ffd700', 'Gold'),
    'Tedorigawa Line.mediawiki': ('D', '#663300', 'Dark Brown'),
    'Hitotsubashi Line.mediawiki': ('H', '#dc143c', 'Crimson'),
    'Tokushige Line.mediawiki': ('G', '#008080', 'Teal'),
    'Nankō Port Town Line.mediawiki': ('P', '#71a7d8', 'Light Blue'),
}

for filename, (lc, hex_color, color_name) in line_files.items():
    filepath = os.path.join(articles_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    changed = False
    
    # 1. Fix color field: remove # prefix (template adds it)
    # Current: | color = #9370DB
    # New: | color = 9370DB
    old_color = f'| color = {hex_color}'
    new_color = f'| color = {hex_color[1:]}'  # without #
    if old_color in content:
        content = content.replace(old_color, new_color)
        changed = True
    
    # 2. Remove color text field (template doesn't use it)
    # Pattern: | color text = white/black
    content = re.sub(r'\| color text = [^\r\n]+\r?\n', '', content)
    changed = True
    
    # 3. Add mapcolor field after the color field
    # The template has a "Color on map" field (data16/label16)
    if f'| mapcolor =' not in content:
        content = content.replace(new_color, new_color + f'\n| mapcolor = {color_name} ({{{{color box|{hex_color}|border=darkgray}}}})')
        changed = True
    
    if changed:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"  {lc}: Fixed infobox color (removed #, added mapcolor, removed color text)")
    else:
        print(f"  {lc}: No changes needed")

print("\nDone!")
