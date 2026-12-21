import json
import sys
import requests

sys.stdout.reconfigure(encoding='utf-8')

# ============================================================
# Load subset data
# ============================================================
with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\g_line_subset.json', 'r', encoding='utf-8') as f:
    subset = json.load(f)

stations = subset['stations']
transfers = subset['transfers']

# ============================================================
# Helper functions
# ============================================================

def format_transfer(t):
    """Format a single transfer entry."""
    if t['type'] == 'metro':
        code = t['code']
        seq = int(t['seq'])
        wiki_title = t['wiki_title']
        display = t['display']
        omsn = f"{{{{OMSN|{code}|{seq:02d}}}}}"
        if wiki_title != display:
            return f"{omsn} [[{wiki_title}|{display}]]"
        else:
            return f"{omsn} [[{display}]]"
    elif t['type'] == 'or':
        return f"[[{t['wiki']}]]"
    elif t['type'] == 'private':
        return f"[[{t['wiki']}]]"
    return ''

def format_location(ward):
    """Format the location field."""
    if ward:
        return f"{ward}-ku, Okami"
    else:
        return ""

# ============================================================
# Build the article
# ============================================================

# --- Short description ---
article = "{{Short description|Metro line in Okami, Okaiken}}\n"

# --- Infobox ---
article += "{{Infobox rail line\n"
article += "| logo = Okami Metro Tokushige line symbol.svg\n"
article += "| logosize = 50px\n"
article += "| name = Tokushige Line\n"
article += "| color = 008080\n"
article += "| mapcolor = Teal ({{color box|#008080|border=darkgray}})\n"
article += "| type = [[Rapid transit]]\n"
article += "| system = [[Okami Metro]]\n"
article += "| status = Operating\n"
article += "| locale = [[Okami]], [[Okaiken]]\n"
article += "| terminals = [[Tedori Chuo]]<br>[[Tobe Museum]]\n"
article += "| stations = 35\n"
article += "| start = [[Tedori Chuo]]\n"
article += "| end = [[Tobe Museum]]\n"
article += "| open = 1976\n"
article += "| owner = [[Okami Metro Co., Ltd.]]\n"
article += "| operator = [[Okami Metro Co., Ltd.]]\n"
article += "| stock = [[#Rolling stock|5000 series, 2000 series]]\n"
article += "| track gauge = {{RailGauge|sg|allk=on}}\n"
article += "| el = 1,500 V DC [[overhead catenary]]\n"
article += "| length = {{cvt|38.5|km|mi|abbr=on}}\n"
article += "| speed = {{cvt|80|km/h|mph|abbr=on}}\n"
article += "}}\n\n"

# --- Introduction ---
article += "The '''Tokushige Line''' (\u5fb3\u91cd\u7dda ''Tokushige-sen'') is a [[rapid transit]] line operated by [[Okami Metro Co., Ltd.]] in [[Okami]], [[Okaiken]]. It is designated as '''Line G''' of the Okami Metro network and is distinguished by its teal color ({{color box|#008080|border=darkgray}} Teal). The line runs from [[Tedori Chuo]] in the north to [[Tobe Museum]] in the south, spanning {{cvt|38.5|km|mi|abbr=on}} and serving 35 stations. It is one of the longest lines in the Okami Metro network, traversing numerous wards across the city from the northern residential districts through the commercial core to the southern suburbs.\n\n"

article += "The Tokushige Line serves as a major cross-city corridor, providing connections to most other Okami Metro lines as well as [[Okaiken Railways]] (OR) commuter services and several private railway lines. Key interchange stations include [[Tedori Chuo]] ({{OMSN|B|06}} [[Nanboku Line]]), [[Futaguchi]] ({{OMSN|T|19}} [[Tozai Line (Okami)|Tozai Line]]), [[Kawabata-kyo]] ({{OMSN|M|11}} [[Miyoshi Line]]), [[Aoyama]] ({{OMSN|B|18}} [[Nanboku Line]]), [[City Hall]] ({{OMSN|C|20}} [[Ch\u016b\u014d Line (Okami)|Ch\u016b\u014d Line]]), [[Takagawa]] ({{OMSN|A|14}} [[Asahi Line]], {{OMSN|N|23}} [[Nagata Line]]), and [[Minami Okami]] ({{OMSN|T|57}} [[Tozai Line (Okami)|Tozai Line]], [[OR Main Line]], [[OR Minato Line]], [[OR Okami Loop Line]]).\n\n"

# --- History ---
article += "==History==\n\n"
article += "The Tokushige Line was conceived in the late 1960s as part of the third phase of expansion of the Okami Metro network. The rapid growth of Okami's southern suburbs during the post-war economic boom created demand for a direct rail connection between the northern residential districts and the developing areas around Tobe. The route was finalized in 1971, and construction began in 1973.\n\n"
article += "The line opened in stages, with the first segment between [[Tedori Chuo]] and [[Kami-cho]] entering service in 1976. The southern extension to [[Tobe Museum]] was completed in 1984, bringing the line to its full 35-station configuration. The construction of the southern sections required tunneling beneath several waterways, which presented significant engineering challenges.\n\n"
article += "In 2018, as part of the privatization of the Okami Municipal Transportation Bureau, the Tokushige Line was transferred to the newly formed [[Okami Metro Co., Ltd.]] The aging 1000 series trains were retired and replaced by the new [[Okami Metro 5000 series|5000 series]] trains, manufactured by [[Okami Heavy Industries]].\n\n"

# --- Stations ---
article += "==Stations==\n\n"
article += "''\u5fb3\u91cd\u7dda'', Line G. 35 stations, {{cvt|38.5|km|mi|abbr=on}}. Opened 1976. 8 cars (Type B).\n\n\n"
article += '{| class="wikitable sortable" style="margin:auto; text-align:center;"\n'
article += "! # !! Station !! Sanese !! Location !! Interchange\n"

for st in stations:
    code = st['code']  # e.g., "G01"
    num_str = code[1:]  # e.g., "01"
    omsn = f"{{{{OMSN|G|{num_str}}}}}"
    name = st['name_en']  # Already without (G) tags
    sanese = st['name_jp']
    ward = st['ward']
    location = format_location(ward)

    # Get transfers for this station
    seq_key = str(st['sequence'])
    station_transfers = transfers.get(seq_key, [])
    transfer_strs = [format_transfer(t) for t in station_transfers]
    transfer_str = "<br>".join(transfer_strs) if transfer_strs else ""

    article += f"|-\n| {omsn} || {name} || {sanese} || {location} || {transfer_str}\n"

article += "|}\n\n"

# --- Rolling stock ---
article += "==Rolling stock==\n\n"
article += "===Current===\n"
article += "* '''5000 series''' \u2014 The primary rolling stock of the Tokushige Line, introduced in 2018 by [[Okami Heavy Industries]]. These 8-car Type B trains feature modern passenger information systems, energy-efficient motors, and improved accessibility features. The 5000 series was designed specifically for the privatized Okami Metro and is shared with other Type B lines in the network.\n"
article += "* '''2000 series''' \u2014 A legacy fleet dating to 1984, these trains were extensively refurbished in 2018 to extend their service life. The refurbishment included new interiors, updated propulsion systems, and improved lighting. The 2000 series is being progressively phased out as additional 5000 series trains are delivered.\n\n"
article += "===Historical===\n"
article += "* '''1000 series''' \u2014 The original rolling stock used when the line opened in 1976. These trains were retired in 2018 following the privatization of the transportation bureau.\n\n"

# --- See also ---
article += "==See also==\n"
article += "* [[Okami Metro]]\n"
article += "* [[List of Okami Metro stations]]\n"
article += "* [[Okami Heavy Industries]]\n"
article += "* [[Transport in Okami]]\n\n"

# --- References ---
article += "==References==\n"
article += "{{Reflist}}\n\n"

# --- Categories ---
article += "[[Category:Okami Metro]]\n"
article += "[[Category:Okaiken railways]]\n"
article += "[[Category:Railway lines opened in 1976]]\n"
article += "[[Category:Standard gauge railways in Okaiken]]\n"

# ============================================================
# Print the article for verification
# ============================================================
print("=== Generated Article ===")
print(article)
print("=== Article length:", len(article), "chars ===\n")

# ============================================================
# Push to TALOD Miraheze wiki
# ============================================================

# Load credentials
with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

wiki_config = config['wiki']
api_url = wiki_config['url']
username = wiki_config['bot_username']
password = wiki_config['bot_password']

# Create session
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/1.0 (Letta Code)'})

# Step 1: Get login token
print("Getting login token...")
resp = session.get(api_url, params={
    'action': 'query',
    'meta': 'tokens',
    'type': 'login',
    'format': 'json'
})
login_token = resp.json()['query']['tokens']['logintoken']
print("  Login token obtained.")

# Step 2: Login
print("Logging in...")
login_resp = session.post(api_url, data={
    'action': 'login',
    'lgname': username,
    'lgpassword': password,
    'lgtoken': login_token,
    'format': 'json'
})
login_result = login_resp.json()
if login_result.get('login', {}).get('result') == 'Success':
    print("  Login successful.")
else:
    print(f"  Login failed: {login_result}")
    sys.exit(1)

# Step 3: Get CSRF token
print("Getting CSRF token...")
resp = session.get(api_url, params={
    'action': 'query',
    'meta': 'tokens',
    'format': 'json'
})
csrf_token = resp.json()['query']['tokens']['csrftoken']
print("  CSRF token obtained.")

# Step 4: Edit the page
print("Pushing article to wiki...")
edit_resp = session.post(api_url, data={
    'action': 'edit',
    'title': 'Tokushige Line',
    'text': article,
    'summary': 'Updated infobox format, table format, transfers',
    'token': csrf_token,
    'format': 'json',
    'bot': True
})
edit_result = edit_resp.json()
if edit_result.get('edit', {}).get('result') == 'Success':
    print(f"  Article pushed successfully! Page ID: {edit_result['edit'].get('pageid')}")
elif edit_result.get('edit', {}).get('result') == 'nochange':
    print(f"  No change needed for article.")
else:
    print(f"  Edit failed: {edit_result}")

print("\nDone!")
