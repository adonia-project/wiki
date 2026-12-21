"""Generate the full Template:Okaiken Interactive Map with correct positions.

Uses prefecture capital coordinates converted to pixel positions.
"""
import requests, json, sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)
wiki_url = config['wiki']['url']
session = requests.Session()
headers = {'User-Agent': 'Takeru-Sync/1.0'}

# Get the municipalities list
resp = session.get(wiki_url, params={
    'action': 'query', 'titles': 'List of municipalities in Okaiken', 'prop': 'revisions',
    'rvprop': 'content', 'format': 'json'
}, headers=headers)
data = resp.json()
pages = data['query']['pages']
pid = list(pages.keys())[0]
content = pages[pid]['revisions'][0]['*']

# Parse prefecture data - get the FIRST municipality for each prefecture (the capital)
prefecture_coords = {}
seen_prefectures = set()

for line in content.split('\n'):
    if '||' not in line or '[[' not in line:
        continue
    parts = line.split('||')
    if len(parts) < 7:
        continue

    # Extract prefecture name
    pref_match = re.search(r'\[\[([^\]]+? Prefecture)\]\]', parts[2])
    if not pref_match:
        pref_match = re.search(r'\[\[(Okami Metropolis)\]\]', parts[2])
        if not pref_match:
            pref_match = re.search(r'\[\[(Toyozawa Metropolis)\]\]', parts[2])
    if not pref_match:
        continue

    pref_name = pref_match.group(1)
    if pref_name in seen_prefectures:
        continue
    seen_prefectures.add(pref_name)

    # Extract coordinates - two formats:
    # Format 1: 14.01764°S 162.53957°E (plain text)
    # Format 2: {{coord|-14.01764|162.53957|display=inline}} (template)
    lat, lon = None, None

    coord_match = re.search(r'([\d.]+)\xb0S\s*([\d.]+)\xb0E', parts[-1])
    if coord_match:
        lat = -float(coord_match.group(1))
        lon = float(coord_match.group(2))
    else:
        coord_match2 = re.search(r'\{\{[Cc]oord\|(-?[\d.]+)\|(-?[\d.]+)\|', parts[-1])
        if coord_match2:
            lat = float(coord_match2.group(1))
            lon = float(coord_match2.group(2))

    if lat is not None and lon is not None:
        prefecture_coords[pref_name] = (lat, lon)

# Verify we have all 48
print(f"Parsed {len(prefecture_coords)} prefectures from municipalities list")

# Map bounds
MAP_LEFT = 155.5
MAP_RIGHT = 173.0
MAP_TOP = -11.0
MAP_BOTTOM = -27.5
SVG_WIDTH = 2002.689
SVG_HEIGHT = 1782.483
DISPLAY_WIDTH = 850
SCALE = DISPLAY_WIDTH / SVG_WIDTH

# Offset to center the flag+text block on the calculated position
# {{Image label}} anchors at top-left of text block, but we want the
# CENTER of the flag+text to sit on the prefecture coordinates.
# Shifting upper-left = adding positive offset to x,y params (less negative)
CENTER_OFFSET_X = 25  # shift left to center horizontally
CENTER_OFFSET_Y = 15  # shift up to center vertically

# Per-prefecture fine-tuning (additional offset from center)
FINE_TUNE = {
    'Aomori Prefecture':   (0, 20),    # 20px down from center
    'Miyagi Prefecture':   (5, 0),      # 5px right from center
    'Ogasawara Prefecture': (-5, 0),    # 5px left from center
    'Seto Prefecture':     (-5, -20),   # 20px up, 5px left from center
}

def latlon_to_image_label(lat, lon, pref_name):
    svg_x = (lon - MAP_LEFT) / (MAP_RIGHT - MAP_LEFT) * SVG_WIDTH
    svg_y = (MAP_TOP - lat) / (MAP_TOP - MAP_BOTTOM) * SVG_HEIGHT
    disp_x = svg_x * SCALE
    disp_y = svg_y * SCALE
    # Base offset to center the block
    x = -round(disp_x) + CENTER_OFFSET_X
    y = -round(disp_y) + CENTER_OFFSET_Y
    # Apply fine-tuning
    if pref_name in FINE_TUNE:
        dx, dy = FINE_TUNE[pref_name]
        x += dx
        y += dy
    return int(x), int(y)

# Display names
pref_display = {
    'Okami Metropolis': 'OMA',
    'Toyozawa Metropolis': 'TMA',
}

# Per-prefecture fine-tuning offsets (in rendered pixels)
# Positive dx = shift right, negative dx = shift left
# Positive dy = shift down, negative dy = shift up
FINE_TUNE = {
    'Aomori Prefecture':   (0, 20),    # 20px down
    'Miyagi Prefecture':   (5, 0),     # little bit to the right
    'Ogasawara Prefecture': (-5, 0),   # little bit to the left
    'Seto Prefecture':     (-5, -20),  # 20px up, 5px to the left
}

# Generate template lines
lines = []
for pref_name in sorted(prefecture_coords.keys(), key=lambda x: prefecture_coords[x][0]):
    lat, lon = prefecture_coords[pref_name]
    x, y = latlon_to_image_label(lat, lon, pref_name)
    # Apply fine-tuning: dx shifts right (more negative x param), dy shifts down (more negative y param)
    if pref_name in FINE_TUNE:
        dx, dy = FINE_TUNE[pref_name]
        x -= dx  # negative x param, so +dx rendered = -dx in param
        y -= dy  # negative y param, so +dy rendered = -dy in param
    display = pref_display.get(pref_name, pref_name.replace(' Prefecture', ''))
    scale_param = '{{{width|-1}}}'
    line = '{{Image label|x=' + str(x) + '|y=' + str(y) + '|scale=' + scale_param + '|text= {{small|{{flagicon|' + pref_name + '}}<br>\'\'\'[[' + pref_name + '|' + display + ']]\'\'\'}}}}'
    lines.append(line)

# Build the full template
template = '<div style="position: relative; {{{options|<!-- this tests fine, which is what I needed: float:right -->}}};">\n'
template += '[[File:Prefectures of Okaiken.svg|850px|An Interactive Clickable Map of Okaiken]]<div style="font-size:85%">\n\n'
template += '\n'.join(lines)
template += '\n</div></div>'

print(f"Generated {len(lines)} prefecture labels")
print(f"Template size: {len(template)} chars")

# Save to file
with open('B:/02_GIT CONNECTED/wiki/okaiken_interactive_map.wikitext', 'w', encoding='utf-8') as f:
    f.write(template)
print("Saved to okaiken_interactive_map.wikitext")

# Show a preview
print("\n=== Preview (first 10 lines) ===")
for line in lines[:10]:
    print(line)
