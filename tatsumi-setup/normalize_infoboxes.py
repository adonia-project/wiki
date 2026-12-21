import requests, json, sys, re, time
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

API_URL = config['wiki']['url']
S = requests.Session()
S.headers.update({'User-Agent': 'Takeru-Sync/1.0 (Letta Code)'})

r = S.get(API_URL, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
login_token = r.json()['query']['tokens']['logintoken']
r = S.post(API_URL, data={'action': 'login', 'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'], 'lgtoken': login_token, 'format': 'json'})
print(f"Login: {r.json().get('login', {}).get('result')}")

r = S.get(API_URL, params={'action': 'query', 'meta': 'tokens', 'format': 'json'})
edit_token = r.json()['query']['tokens']['csrftoken']

def pull_article(title):
    r = S.get(API_URL, params={'action': 'parse', 'page': title, 'prop': 'wikitext', 'format': 'json'}, timeout=30)
    data = r.json()
    return data['parse']['wikitext']['*'] if 'parse' in data else None

def push_article(title, text, summary):
    r = S.post(API_URL, data={'action': 'edit', 'title': title, 'text': text,
        'token': edit_token, 'summary': summary, 'format': 'json', 'bot': '1'})
    result = r.json()
    if 'edit' in result and result['edit']['result'] == 'Success':
        print(f"  Pushed '{title}' — revid {result['edit'].get('newrevid', '?')}")
    else:
        print(f"  FAILED: {result}")

# Color names for mapcolor
color_names = {
    'A': ('32CD32', 'Lime Green'),
    'B': ('4169E1', 'Blue'),
    'C': ('009E60', 'Green'),
    'D': ('663300', 'Dark Brown'),
    'G': ('008080', 'Teal'),
    'H': ('dc143c', 'Crimson'),
    'I': ('d46f09', 'Light Brown'),
    'K': ('910f91', 'Purple'),
    'M': ('9370DB', 'Lavender'),
    'N': ('ff0099', 'Pink'),
    'P': ('71a7d8', 'Light Blue'),
    'S': ('ffd700', 'Gold'),
    'T': ('f4a460', 'Orange'),
}

wiki_titles = {
    'A': 'Asahi Line', 'B': 'Nanboku Line (Okami)', 'C': 'Chūō Line (Okami)',
    'D': 'Tedorigawa Line', 'G': 'Tokushige Line', 'H': 'Hitotsubashi Line',
    'I': 'Imaichi Line', 'K': 'Tokuyama Line', 'N': 'Nagata Line',
    'P': 'Nankō Port Town Line', 'S': 'Shitayanagi Line', 'T': 'Tozai Line (Okami)'
}

# For each article, extract current infobox values, then rebuild to match Miyoshi format
for code, title in sorted(wiki_titles.items()):
    content = pull_article(title)
    if not content:
        print(f"\n  {code} {title}: NOT FOUND")
        continue

    # Extract infobox
    infobox_match = re.search(r'\{\{Infobox rail line\n(.*?)\n\}\}', content, re.DOTALL)
    if not infobox_match:
        print(f"\n  {code} {title}: NO INFOBOX")
        continue

    infobox_text = infobox_match.group(0)

    # Extract values
    def get_field(name):
        match = re.search(rf'\|\s*{re.escape(name)}\s*=\s*(.*?)(?=\n\||\n\}})', infobox_text)
        return match.group(1).strip() if match else None

    logo = get_field('logo')
    logosize = get_field('logosize') or '50px'
    name = get_field('name')
    color = get_field('color') or ''
    color = color.lstrip('#')  # Remove # prefix if present
    type_val = get_field('type') or '[[Rapid transit]]'
    system = get_field('system') or '[[Okami Metro]]'
    locale = get_field('locale') or '[[Okami]], [[Okaiken]]'
    terminals = get_field('terminals') or ''
    stations = get_field('stations') or ''
    start = get_field('start') or ''
    end = get_field('end') or ''
    open_val = get_field('open') or ''
    owner = get_field('owner') or '[[Okami Metro Co., Ltd.]]'
    operator = get_field('operator') or '[[Okami Metro Co., Ltd.]]'
    stock = get_field('stock') or ''
    gauge = get_field('track gauge') or get_field('track_gauge')
    el = get_field('el')
    length = get_field('length') or ''
    speed = get_field('speed') or ''

    # Normalize terminals: {{station|X}} → [[X]]
    terminals = re.sub(r'\{\{station\|([^}]+)\}\}', r'[[\1]]', terminals)

    # Normalize speed: remove mph if present
    speed = re.sub(r'\|mph\|', '|', speed)

    # Normalize stock: [[Okami Metro XXX series|XXX series]] → [[#Rolling stock|XXX series]]
    stock = re.sub(r'\[\[Okami Metro (\d+ series)\|(\1)\]\]', r'[[#Rolling stock|\1]]', stock)
    # Also handle multiple series with individual links
    stock = re.sub(r'\[\[Okami Metro (\d+ series)\|\1\]\]', r'[[#Rolling stock|\1]]', stock)
    # Remove any "(Type X, N-car)" appended to stock
    stock = re.sub(r'\s*\(Type [A-Z], \d+-car\)\s*$', '', stock)

    # Build mapcolor
    hex_color, color_name = color_names[code]
    mapcolor = f'{color_name} ({{{{color box|#{hex_color}|border=darkgray}}}})'

    # Build track gauge
    if not gauge:
        if code == 'P':
            gauge = None  # AGT, no gauge
        else:
            gauge = '{{RailGauge|sg|allk==on}}'

    # Build new infobox matching Miyoshi format
    new_infobox = '{{Infobox rail line\n'
    new_infobox += f'| logo = {logo}\n'
    new_infobox += f'| logosize = {logosize}\n'
    new_infobox += f'| name = {name}\n'
    new_infobox += f'| color = {color}\n'
    new_infobox += f'| mapcolor = {mapcolor}\n'
    new_infobox += f'| type = {type_val}\n'
    new_infobox += f'| system = {system}\n'
    new_infobox += f'| status = Operating\n'
    new_infobox += f'| locale = {locale}\n'
    new_infobox += f'| terminals = {terminals}\n'
    new_infobox += f'| stations = {stations}\n'
    new_infobox += f'| start = {start}\n'
    new_infobox += f'| end = {end}\n'
    new_infobox += f'| open = {open_val}\n'
    new_infobox += f'| owner = {owner}\n'
    new_infobox += f'| operator = {operator}\n'
    new_infobox += f'| stock = {stock}\n'
    if gauge:
        new_infobox += f'| track gauge = {gauge}\n'
    if el:
        new_infobox += f'| el = {el}\n'
    new_infobox += f'| length = {length}\n'
    new_infobox += f'| speed = {speed}\n'
    new_infobox += '}}'

    # Replace old infobox
    new_content = content[:infobox_match.start()] + new_infobox + content[infobox_match.end():]

    if new_content != content:
        print(f"\n  {code} {title}:")
        push_article(title, new_content, f'Normalize infobox to match Miyoshi Line reference format')
        time.sleep(3)
    else:
        print(f"\n  {code} {title}: already matches (no changes)")
