"""Calculate correct Image label positions for each prefecture.

Uses prefecture capital coordinates from the municipalities list
and converts them to pixel positions on the 850px-wide map image.

SVG viewBox: 0 0 2002.689 1782.483
Map bounds: left=155.5, right=173.0, top=-11.0, bottom=-27.5
Display width: 850px
Scale: 850 / 2002.689 = 0.4244

Image label convention: x and y are stored as NEGATIVE values,
scale=-1 flips them back to positive pixel positions.
So: x_param = -(pixel_x), y_param = -(pixel_y)
"""
import requests, json, sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)
wiki_url = config['wiki']['url']
session = requests.Session()
headers = {'User-Agent': 'Takeru-Sync/1.0'}

# Get the municipalities list for prefecture coordinates
resp = session.get(wiki_url, params={
    'action': 'query', 'titles': 'List of municipalities in Okaiken', 'prop': 'revisions',
    'rvprop': 'content', 'format': 'json'
}, headers=headers)
data = resp.json()
pages = data['query']['pages']
pid = list(pages.keys())[0]
content = pages[pid]['revisions'][0]['*']

# Parse municipality data: | [[CityName]] || Japanese || [[Prefecture]] || Pop || Area || Density || Coordinates
# We need the PREFECTURE CAPITAL coordinates for each prefecture
# The first entry for each prefecture is typically the capital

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
    
    # Skip if we already have this prefecture (use first = capital)
    if pref_name in seen_prefectures:
        continue
    seen_prefectures.add(pref_name)
    
    # Extract coordinates from last column
    coord_match = re.search(r'([\d.]+)°S\s*([\d.]+)°E', parts[-1])
    if coord_match:
        lat = float(coord_match.group(1))
        lon = float(coord_match.group(2))
        prefecture_coords[pref_name] = (lat, lon)

# Map bounds
MAP_LEFT = 155.5
MAP_RIGHT = 173.0
MAP_TOP = -11.0
MAP_BOTTOM = -27.5
SVG_WIDTH = 2002.689
SVG_HEIGHT = 1782.483
DISPLAY_WIDTH = 850
SCALE = DISPLAY_WIDTH / SVG_WIDTH

def latlon_to_image_label(lat, lon):
    """Convert lat/lon to Image label x,y parameters (negative values)."""
    # Convert to SVG pixel coordinates
    svg_x = (lon - MAP_LEFT) / (MAP_RIGHT - MAP_LEFT) * SVG_WIDTH
    svg_y = (MAP_TOP - lat) / (MAP_TOP - MAP_BOTTOM) * SVG_HEIGHT
    
    # Convert to display pixel coordinates
    disp_x = svg_x * SCALE
    disp_y = svg_y * SCALE
    
    # Image label uses negative values (scale=-1 flips them)
    return int(-round(disp_x)), int(-round(disp_y))

# Print all prefecture positions
print(f"Found {len(prefecture_coords)} prefectures\n")

# Also need to handle prefectures not in the municipalities list
# Add Toyozawa Metropolis manually (it's a metropolis, not a regular prefecture)
if 'Toyozawa Metropolis' not in prefecture_coords:
    prefecture_coords['Toyozawa Metropolis'] = (20.49836, 164.25098)

# Sort by latitude for display
for pref_name in sorted(prefecture_coords.keys(), key=lambda x: prefecture_coords[x][0]):
    lat, lon = prefecture_coords[pref_name]
    x, y = latlon_to_image_label(lat, lon)
    print(f"{pref_name}: lat={lat:.4f}°S, lon={lon:.4f}°E -> x={x}, y={y}")

# Now generate the template
print("\n\n=== TEMPLATE GENERATION ===\n")

# Map of prefecture name -> short display name
pref_display = {
    'Okami Metropolis': 'OMA',
    'Toyozawa Metropolis': 'TMA',
}

for pref_name in sorted(prefecture_coords.keys(), key=lambda x: prefecture_coords[x][0]):
    lat, lon = prefecture_coords[pref_name]
    x, y = latlon_to_image_label(lat, lon)
    display = pref_display.get(pref_name, pref_name.replace(' Prefecture', ''))
    print(f"{{{{Image label|x={x}|y={y}|scale={{{{{width|-1}}}}}|text= {{{{small|{{{{flagicon|{pref_name}}}}}<br>'''''[[{pref_name}|{display}]]'''''}}}}}}}}")
