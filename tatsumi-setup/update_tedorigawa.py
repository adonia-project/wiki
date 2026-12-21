#!/usr/bin/env python3
"""
Update the Tedorigawa Line wiki article with:
1. Infobox: add logo, change name from {{OMSN|D|00}} Tedorigawa Line to Tedorigawa Line
2. Table: "Ward" -> "Location", location format with -ku suffix
3. Station names: strip (D) suffixes
4. Transfers: use GIS coordinate matching (0.003 tolerance)
5. Push to TALOD Miraheze wiki
"""

import json, sys, os, requests, time

sys.stdout.reconfigure(encoding='utf-8')

# ============================================================
# LOAD DATA
# ============================================================
DATA_PATH = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json'
CONFIG_PATH = r'B:\02_GIT CONNECTED\wiki\sync_config.json'

with open(DATA_PATH, 'r', encoding='utf-8-sig') as f:
    all_data = json.load(f)

with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    config = json.load(f)

# ============================================================
# METRO LINE NAME MAPPING
# ============================================================
METRO_LINE_NAMES = {
    'A': 'Asahi Line',
    'B': 'Nanboku Line (Okami)',
    'C': 'Chūō Line (Okami)',
    'D': 'Tedorigawa Line',
    'G': 'Tokushige Line',
    'H': 'Hitotsubashi Line',
    'I': 'Imaichi Line',
    'K': 'Kawaramachi Line',
    'M': 'Miyoshi Line',
    'N': 'Nagata Line',
    'P': 'Nankō Port Town Line',
    'S': 'Shitayanagi Line',
    'T': 'Tozai Line (Okami)',
}

# ============================================================
# COORDINATE MATCHING FOR TRANSFERS
# ============================================================
TOLERANCE = 0.003  # ~300m tolerance for coordinate matching

def coords_match(lat1, lon1, lat2, lon2, tol=TOLERANCE):
    """Check if two coordinates are within tolerance."""
    return abs(lat1 - lat2) < tol and abs(lon1 - lon2) < tol

def find_transfers_for_station(station_lat, station_lon, d_code):
    """Find all transfer lines for a station by matching coordinates."""
    transfers = []
    
    # Check metro lines (skip D line itself)
    metro = all_data.get('metro', {})
    for line_code, stations in metro.items():
        if line_code == 'D':
            continue
        for st in stations:
            if coords_match(station_lat, station_lon, st['lat'], st['lon']):
                line_name = METRO_LINE_NAMES.get(line_code, f'Line {line_code}')
                st_num = st['code']  # e.g., "H10"
                num_part = st_num[1:]  # e.g., "10"
                transfers.append({
                    'type': 'metro',
                    'line_code': line_code,
                    'line_name': line_name,
                    'station_code': st_num,
                    'station_num': num_part,
                    'station_name': st['name_en'],
                    'sort_key': line_code,
                })
    
    # Check OR lines
    or_lines = all_data.get('or', {})
    for line_key, line_data in or_lines.items():
        for st in line_data.get('stations', []):
            st_lat = st.get('lat')
            st_lon = st.get('lon')
            if st_lat is None or st_lon is None:
                continue
            if coords_match(station_lat, station_lon, st_lat, st_lon):
                transfers.append({
                    'type': 'or',
                    'line_name': line_key,
                    'station_name': st.get('name_en', ''),
                    'sort_key': 'Z' + line_key,  # OR lines after metro lines
                })
                # Check for Shinkansen in hub_info
                hub_info = st.get('hub_info', '')
                if hub_info and 'Shinkansen:' in hub_info:
                    parts = hub_info.split('Shinkansen:')
                    if len(parts) > 1:
                        shinkansen_name = parts[1].strip()
                        # Check if there's a second part with more hub_info
                        if '\n' in shinkansen_name:
                            shinkansen_name = shinkansen_name.split('\n')[0].strip()
                        transfers.append({
                            'type': 'shinkansen',
                            'line_name': 'Shinkansen',
                            'station_name': shinkansen_name,
                            'sort_key': 'ZZ',
                        })
    
    # Check private lines
    private_lines = all_data.get('private', {})
    for line_key, line_data in private_lines.items():
        for st in line_data.get('stations', []):
            st_lat = st.get('lat')
            st_lon = st.get('lon')
            if st_lat is None or st_lon is None:
                continue
            if coords_match(station_lat, station_lon, st_lat, st_lon):
                transfers.append({
                    'type': 'private',
                    'line_name': line_key,
                    'station_name': st.get('name_en', ''),
                    'sort_key': 'Y' + line_key,  # Private lines after OR lines
                })
    
    # Sort by sort_key
    transfers.sort(key=lambda t: t['sort_key'])
    
    return transfers

def format_transfers(transfers):
    """Format transfer list into wiki markup."""
    if not transfers:
        return ''
    
    # Deduplicate: for metro transfers, deduplicate by station_code (keep all different stations)
    # For OR/private transfers, deduplicate by line name (keep first occurrence)
    seen_metro = set()
    seen_other = set()
    unique_transfers = []
    for t in transfers:
        if t['type'] == 'metro':
            key = t['station_code']
            if key not in seen_metro:
                seen_metro.add(key)
                unique_transfers.append(t)
        else:
            key = (t['type'], t['line_name'])
            if key not in seen_other:
                seen_other.add(key)
                unique_transfers.append(t)
    
    parts = []
    for t in unique_transfers:
        if t['type'] == 'metro':
            # Format: {{OMSN|X|##}} [[Line Name|Line Name]]
            parts.append(f"{{{{OMSN|{t['line_code']}|{t['station_num']}}}}} [[{t['line_name']}|{t['line_name']}]]")
        elif t['type'] in ('or', 'private'):
            # Format: [[Line Name]]
            parts.append(f"[[{t['line_name']}]]")
        elif t['type'] == 'shinkansen':
            # Format: [[Shinkansen]]
            parts.append(f"[[Shinkansen]]")
    
    return '<br>'.join(parts)

# ============================================================
# STATION NAME PROCESSING
# ============================================================
def strip_d_suffix(name):
    """Remove the (D) suffix from station names."""
    if name.endswith(' (D)'):
        return name[:-4]
    return name

def format_location(ward):
    """Format ward as 'Ward-ku, Okami'."""
    if not ward:
        return 'Okami'
    return f'{ward}-ku, Okami'

# ============================================================
# BUILD THE UPDATED ARTICLE
# ============================================================
def build_article():
    # Get D line stations
    d_stations = all_data['metro']['D']
    
    # Build the infobox
    infobox = """{{Short description|Metro line in Okami, Okaiken}}
{{Infobox rail line
| name = Tedorigawa Line
| logo = [[File:Okami Metro Tedorigawa line symbol.svg|50px]]
| color = 663300
| mapcolor = Dark Brown ({{color box|#663300|border=darkgray}})
| type = [[Rapid transit]]
| system = [[Okami Metro]]
| status = Operating
| locale = [[Okami]], [[Okaiken]]
| terminals = [[Nami-cho]]<br>[[Hon-Karasaki]]
| stations = 37
| start = [[Nami-cho]]
| end = [[Hon-Karasaki]]
| open = 1981
| owner = [[Okami Metro Co., Ltd.]]
| operator = [[Okami Metro Co., Ltd.]]
| stock = [[Okami Metro 6000 series|6000 series]], [[Okami Metro 2000 series|2000 series]]
| track gauge = {{RailGauge|sg|allk=on}}
| el = 750 V DC [[third rail]]
| length = {{cvt|53.2|km|mi|abbr=on}}
| speed = {{cvt|80|km/h|mph|abbr=on}}
| ridership = 580,000 (FY2025)
}}"""

    # Build the intro (keep existing intro)
    intro = """
The {{nihongo|'''Tedorigawa Line'''|手取川線|Tedorigawa-sen}} is a [[rapid transit]] line operated by [[Okami Metro Co., Ltd.]] in [[Okami]], [[Okaiken]]. Designated as '''Line 10''' of the Okami Metro network, it is identified by the color '''dark brown''' ({{HTML color|#663300}}) and carries the line code '''D'''. The line runs from {{nihongo|Nami-cho|波町}} in the southwest to {{nihongo|Hon-Karasaki|本唐崎}} in the northwest, spanning {{cvt|53.2|km|mi|0}} and serving 37 stations. It is the longest line in the Okami Metro system by station count, tied with the [[Tozai Line (Okami)|Tozai Line]] in terms of total stations.

The Tedorigawa Line is distinguished by its route through Okami's [[port]] and [[waterfront]] districts. The line passes through the Minato (port), Nagisa (waterfront), and Kuroshio (black tide) areas, serving as a critical transit link for the city's maritime industrial zones. The line's name derives from the Tedorigawa, a river that flows through the western portions of Okami, and the alignment roughly follows the river's course through several wards before curving northward through the port district.

The line offers interchanges with 13 other metro lines, making it one of the most connected lines in the network. Major transfer hubs include [[Nagata-cho (D)|Nagata-cho]] (with the [[Chūō Line (Okami)|Chūō Line]] and [[Nankō Port Town Line]]), Kachidoki (with the [[Shitayanagi Line]] and [[Imaichi Line]]), and Tokushige (with the [[Nanboku Line (Okami)|Nanboku Line]]). The line's route through the Mitsu-Minato ward also provides connections to [[Okami-Tobu Airport]] via the [[Imaichi Line]]."""

    # Build the history section (keep existing)
    history = """
==History==

===Planning and construction===

The Tedorigawa Line was conceived in the early 1970s as part of the fourth phase of expansion of the Okami Municipal Subway. The rapid growth of Okami's port and industrial areas following the post-war economic miracle created an urgent need for a transit line that could connect the waterfront districts with the city center and the growing residential suburbs to the northwest. The existing tram network in the port area was increasingly congested, and the narrow streets of the older port districts made surface-level transit expansion impractical.

Construction of the Tedorigawa Line began in 1976. The alignment was designed to serve the densely populated Minato and Mitsu-Minato wards, which housed much of the city's maritime workforce, as well as the growing residential areas of Kawauchi and Karasaki to the northwest. Unlike the [[Shitayanagi Line]], which had been built to narrow gauge, the Tedorigawa Line was constructed to [[standard gauge]] of {{RailGauge|sg|allk=on}}, consistent with the rest of the metro network.

===Opening and early operation===

The first segment of the Tedorigawa Line opened on July 1, 1981, between Nami-cho and Minato, covering approximately 25 kilometers and 23 stations. The opening was timed to coincide with the opening of the [[Nankō Port Town Line]] (New Tram), which together formed a comprehensive transit network for the port area. The Tedorigawa Line's opening was a major milestone for the port district, which had previously relied on buses and the aging tram system.

The second phase of construction extended the line northwest from Minato through the Mitsu-Minato ward to Hon-Karasaki, completing the full route in 1985. This extension brought the total line length to {{cvt|53.2|km|mi|0}} and added 14 new stations, serving the developing suburban areas of Karasaki and the Mitsu-Minato waterfront.

===Modernization===

In the 2000s, the Tedorigawa Line underwent significant modernization. The line received new signaling systems to increase service frequency, and several stations in the port district were renovated with improved accessibility features. The line's stations along the Nagisa and Kuroshio waterfront areas were redesigned to accommodate the growing number of commuters traveling to the newly developed commercial and residential complexes in the area.

Following the privatization of the [[Okami Municipal Transportation Bureau]] in 2018, the Tedorigawa Line received new 6000 series rolling stock manufactured by [[Okami Heavy Industries]], replacing the aging 2000 series trains. The 2000 series fleet, which had been in service since the line's opening in 1981 and was refurbished in 2018, is being progressively phased out. As of 2026, the transition to the 6000 series is nearly complete, with full retirement of the 2000 series expected by 2027."""

    # Build the stations table
    stations_header = """
==Stations==

All stations are located in [[Okami]], [[Okaiken]].

{| class="wikitable sortable" style="margin:auto; text-align:center;"
! # !! Station !! Sanese !! Location !! Interchange"""

    # Build station rows
    station_rows = []
    for st in d_stations:
        code = st['code']  # e.g., D01
        num = code[1:]  # e.g., 01
        name_en = strip_d_suffix(st['name_en'])
        name_jp = st['name_jp']
        ward = st.get('ward', '')
        location = format_location(ward)
        
        # Find transfers
        transfers = find_transfers_for_station(st['lat'], st['lon'], code)
        transfer_str = format_transfers(transfers)
        
        row = f"|-\n| {{{{OMSN|D|{num}}}}} || {name_en} || {name_jp} || {location} || {transfer_str}"
        station_rows.append(row)
    
    stations_table = stations_header + "\n" + "\n".join(station_rows) + "\n|}"

    # Build the rest of the article (keep existing sections)
    rest = """
==Rolling stock==

The Tedorigawa Line operates '''Type C''' rolling stock, consisting of 6-car trains approximately {{cvt|120|m|ft|0}} in length with a car width of {{cvt|2.8|m|ft|0}}. The line shares its rolling stock type with the [[Shitayanagi Line]] and [[Tozai Line (Okami)|Tozai Line]].

;Current fleet
* {{nihongo|'''6000 series'''|6000系}} — Introduced in 2020, manufactured by [[Okami Heavy Industries]]. These trains form the current backbone of the Tedorigawa Line fleet, featuring modern LED lighting, accessibility improvements, and energy-efficient propulsion systems. The 6000 series was designed for standard-gauge operation and is shared across the Type C lines.

;Legacy fleet
* {{nihongo|'''2000 series'''|2000系}} — Introduced in 1981, the same year the Tedorigawa Line opened. The 2000 series was the original rolling stock for the line and served alongside the Shitayanagi Line for nearly four decades. The fleet was refurbished in 2018 to extend its service life, but is now being progressively phased out in favor of the 6000 series. Full retirement is expected by 2027.

==Through-service==

The Tedorigawa Line does not currently operate through-service with any other railway operator. However, the line's standard gauge alignment makes it technically compatible with other Okami Metro lines, and there have been periodic proposals to introduce through-running with the [[Tozai Line (Okami)|Tozai Line]], which also uses Type C rolling stock. As of 2026, no such through-service has been implemented.

The line's extensive interchange network, with 13 transfer hubs, provides passengers with convenient connections to nearly every other line in the Okami Metro system, including the [[Nankō Port Town Line]] at Nagata-cho, which serves the port area in greater detail.

==See also==
* [[Okami Metro]]
* [[Okami Metro 6000 series]]
* [[Okami Metro 2000 series]]
* [[Nankō Port Town Line]]
* [[List of Okami Metro stations]]

==References==
{{Reflist}}

==External links==
* {{Official website|https://www.okami-metro.co.jp/}}

[[Category:Okami Metro]]
[[Category:Okaiken railways]]
[[Category:Railway lines opened in 1981]]"""

    # Combine all sections
    article = infobox + intro + history + "\n" + stations_table + rest
    
    return article

# ============================================================
# PUSH TO WIKI
# ============================================================
def login(session, api_url, username, password):
    """Login to the wiki and return edit token."""
    r = session.get(api_url, params={
        'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'
    })
    login_token = r.json()['query']['tokens']['logintoken']
    
    r = session.post(api_url, data={
        'action': 'login', 'lgname': username, 'lgpassword': password,
        'lgtoken': login_token, 'format': 'json'
    })
    result = r.json()
    if 'login' in result and result['login']['result'] == 'Success':
        print("Login successful")
        return True
    else:
        print(f"Login failed: {result}")
        return False

def get_edit_token(session, api_url):
    """Get CSRF token for editing."""
    r = session.get(api_url, params={'action': 'query', 'meta': 'tokens', 'format': 'json'})
    return r.json()['query']['tokens']['csrftoken']

def push_article(session, api_url, title, content, summary):
    """Push article to wiki."""
    token = get_edit_token(session, api_url)
    r = session.post(api_url, data={
        'action': 'edit', 'title': title, 'text': content,
        'summary': summary, 'token': token, 'format': 'json',
        'bot': True
    })
    result = r.json()
    if 'edit' in result and result['edit']['result'] == 'Success':
        revid = result['edit'].get('newrevid', result['edit'].get('pageid', '?'))
        print(f"  OK: {title} (revid: {revid})")
        return True
    elif 'edit' in result and result['edit']['result'] == 'nochange':
        print(f"  NOCHANGE: {title}")
        return True
    else:
        print(f"  FAIL: {title} - {result}")
        return False

# ============================================================
# MAIN
# ============================================================
if __name__ == '__main__':
    print("=== Building updated Tedorigawa Line article ===")
    article = build_article()
    
    # Save locally for inspection
    output_path = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\Tedorigawa_Line_updated.mediawiki'
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(article)
    print(f"Saved to: {output_path}")
    
    # Print transfer summary
    print("\n=== Transfer Summary ===")
    d_stations = all_data['metro']['D']
    for st in d_stations:
        transfers = find_transfers_for_station(st['lat'], st['lon'], st['code'])
        if transfers:
            name = strip_d_suffix(st['name_en'])
            transfer_descs = []
            for t in transfers:
                if t['type'] == 'metro':
                    transfer_descs.append(f"M:{t['line_code']}{t['station_num']}")
                elif t['type'] == 'or':
                    transfer_descs.append(f"OR:{t['line_name']}")
                elif t['type'] == 'private':
                    transfer_descs.append(f"P:{t['line_name']}")
                elif t['type'] == 'shinkansen':
                    transfer_descs.append(f"Shinkansen")
            print(f"  {st['code']} {name}: {', '.join(transfer_descs)}")
    
    # Push to wiki
    print("\n=== Pushing to TALOD Miraheze ===")
    api_url = config['wiki']['url']
    bot_user = config['wiki']['bot_username']
    bot_pass = config['wiki']['bot_password']
    
    session = requests.Session()
    session.headers.update({'User-Agent': 'Takeru-Sync/1.0 (Letta Code)'})
    
    if login(session, api_url, bot_user, bot_pass):
        push_article(
            session, api_url,
            'Tedorigawa Line',
            article,
            'Updated infobox format, table format, transfers using GIS data'
        )
    else:
        print("Cannot login - article saved locally only")
    
    print("\n=== Done ===")
