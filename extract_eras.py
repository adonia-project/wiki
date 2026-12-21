import sys, re, json
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Politics\List of Emperors of Okaiken.mediawiki', 'r', encoding='utf-8') as f:
    content = f.read()

# Split into table sections by period
periods = re.split(r'===\s*(Miyagi|Heiji|Honda|Modern)', content)

# Extract all emperor entries
# Pattern: sort number, then portrait, personal name, posthumous name, reign+eras, life
pattern = r'\{\{sort\|(\d+)\|(\d+)\}\}.*?\[\[File:(.*?)\|.*?\'\'\'\[\[(.*?)\|(.*?)\]\]\'\'\'.*?<br />{{lang\|ja\|(.*?)}}.*?\|\s*(.*?)<br />\{\{small\}\}(.*?)\{\{/small\}\}(?:<br />\{\{hr\}\}(.*?))?\n\|\s*(.*?)(?:\n\{\{hr\}\}(.*?))?\n'

entries = []
for m in re.finditer(pattern, content, re.DOTALL):
    sort_key = m.group(1)
    num = m.group(2)
    portrait = m.group(3)
    link = m.group(4)
    posthumous = m.group(5)
    kanji = m.group(6)
    reign = m.group(7).strip()
    length = m.group(8).strip()
    era_raw = m.group(9) if m.group(9) else ''
    life = m.group(10).strip()
    desc = m.group(11) if m.group(11) else ''

    # Parse era names from the raw text
    era_names = []
    if era_raw:
        eras = re.findall(r'\[\[([^\]]+?)\]\]', era_raw)
        for e in eras:
            name = e.split('|')[1] if '|' in e else e
            era_names.append(name.strip())

    entries.append({
        'num': int(num),
        'posthumous': posthumous.strip(),
        'kanji': kanji.strip(),
        'reign': reign,
        'length': length,
        'eras': era_names,
        'life': life
    })

# Print results
for e in entries:
    era_str = ', '.join(e['eras']) if e['eras'] else 'NONE'
    print(f"#{e['num']:3d} | {e['posthumous']:30s} | {e['reign']:25s} | {era_str}")

print(f"\nTotal emperors: {len(entries)}")
print(f"Emperors with era names: {sum(1 for e in entries if e['eras'])}")
print(f"Emperors without era names: {sum(1 for e in entries if not e['eras'])}")
