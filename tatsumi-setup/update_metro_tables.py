#!/usr/bin/env python3
"""
Update all 13 Okami Metro line wiki articles.
- Strips (LETTER) tags from station names
- Updates transfers column with Metro, OR, Private, and Shinkansen transfers
- Ensures station codes use {{OMSN|LINE_CODE|SEQUENCE}} format
"""

import json
import math
import re
import os

# ============================================================
# CONFIGURATION
# ============================================================

JSON_PATH = os.path.join(os.path.dirname(__file__), 'all_station_data.json')
ARTICLES_DIR = r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken"

# Metro line code -> (line name, article filename, also-try filename)
METRO_LINES = {
    'M': ('Miyoshi Line', 'Miyoshi Line.mediawiki', None),
    'A': ('Asahi Line', 'Asahi Line (Okami).mediawiki', None),
    'B': ('Chuo Line', 'Chuo Line (Okami).mediawiki', 'Chūō Line (Okami).mediawiki'),
    'C': ('Nanboku Line', 'Nanboku Line (Okami).mediawiki', None),
    'D': ('Tokuyama Line', 'Tokuyama Line (Okami).mediawiki', None),
    'G': ('Tokushige Line', 'Tokushige Line (Okami).mediawiki', None),
    'H': ('Shitayanagi Line', 'Shitayanagi Line (Okami).mediawiki', None),
    'I': ('Hitotsubashi Line', 'Hitotsubashi Line (Okami).mediawiki', None),
    'K': ('Tedorigawa Line', 'Tedorigawa Line (Okami).mediawiki', None),
    'N': ('Nagata Line', 'Nagata Line (Okami).mediawiki', None),
    'P': ('Nanko Port Town Line', 'Port Town Line (Okami).mediawiki', 'Nankō Port Town Line.mediawiki'),
    'S': ('Imaichi Line', 'Imaichi Line (Okami).mediawiki', None),
    'T': ('Tozai Line', 'Tozai Line (Okami).mediawiki', None),
}

# Metro line code -> (display name, wiki article name for transfer links)
# Miyoshi Line has no disambiguation; all others use (Okami)
METRO_LINE_LINKS = {
    'M': ('Miyoshi Line', 'Miyoshi Line'),
    'A': ('Asahi Line', 'Asahi Line (Okami)'),
    'B': ('Chuo Line', 'Chuo Line (Okami)'),
    'C': ('Nanboku Line', 'Nanboku Line (Okami)'),
    'D': ('Tokuyama Line', 'Tokuyama Line (Okami)'),
    'G': ('Tokushige Line', 'Tokushige Line (Okami)'),
    'H': ('Shitayanagi Line', 'Shitayanagi Line (Okami)'),
    'I': ('Hitotsubashi Line', 'Hitotsubashi Line (Okami)'),
    'K': ('Tedorigawa Line', 'Tedorigawa Line (Okami)'),
    'N': ('Nagata Line', 'Nagata Line (Okami)'),
    'P': ('Nanko Port Town Line', 'Port Town Line (Okami)'),
    'S': ('Imaichi Line', 'Imaichi Line (Okami)'),
    'T': ('Tozai Line', 'Tozai Line (Okami)'),
}

# OR line: JSON line name -> (rint code, display name, wiki article name)
OR_LINE_MAP = {
    'OR Main Line': ('O', 'OR Main Line', 'OR Main Line'),
    'OR Okami Loop Line': ('L', 'OR Loop Line', 'OR Okami Loop Line'),
    'OR Fukushima Line': ('F', 'OR Fukushima Line', 'OR Fukushima Line'),
    'OR Iwashi Line': ('W', 'OR Iwashi Line', 'OR Iwashi Line'),
    'OR Iyo Line': ('Y', 'OR Iyo Line', 'OR Iyo Line'),
    'OR Okazaki Line': ('Q', 'OR Okazaki Line', 'OR Okazaki Line'),
    'OR Yamagata Line': ('J', 'OR Yamagata Line', 'OR Yamagata Line'),
    'OR Ishite Line': ('E', 'OR Ishite Line', 'OR Ishite Line'),
    'OR Kurose Line': ('U', 'OR Kurose Line', 'OR Kurose Line'),
    'OR Minato Line': ('V', 'OR Minato Line', 'OR Minato Line'),
    'OR Nishi-Harujima Main Line': ('R', 'OR Nishi-Harujima Line', 'OR Nishi-Harujima Main Line'),
    'OR Nishi-Harujima Main Line (Fukushima - Shinagawa)': ('X', 'OR Nishi-Harujima Line (Fukushima-Shinagawa)', 'OR Nishi-Harujima Main Line (Fukushima - Shinagawa)'),
    'OR Okami-Tobu Line': ('Z', 'OR Okami-Tobu Line', 'OR Okami-Tobu Line'),
    'OR Raisakura Line': ('B', 'OR Raisakura Line', 'OR Raisakura Line'),
    'OR Hazu Line': ('D', 'OR Hazu Line', 'OR Hazu Line'),
}

# Private line: JSON line name -> (rint code, display name, wiki article name)
PRIVATE_LINE_MAP = {
    'Akitetsu Akita Line': ('AK', 'Akitetsu Akita Line', 'Akitetsu Akita Line'),
    'Akitetsu Naraha Line': ('AN', 'Akitetsu Naraha Line', 'Akitetsu Naraha Line'),
    'Akitetsu Yunohara Line': ('AY', 'Akitetsu Yunohara Line', 'Akitetsu Yunohara Line'),
    'Fukukyu Fukushima Line': ('FK', 'Fukukyu Fukushima Line', 'Fukukyu Fukushima Line'),
    'Fukukyu Tomioka Line': ('FT', 'Fukukyu Tomioka Line', 'Fukukyu Tomioka Line'),
    'Okaden Toyohama Line': ('OT', 'Okaden Toyohama Line', 'Okaden Toyohama Line'),
    'Okaden Okazaki Line': ('OO', 'Okaden Okazaki Line', 'Okaden Okazaki Line'),
    'Sanshi Main Line': ('SM', 'Sanshi Main Line', 'Sanshi Main Line'),
    'Tokuden Main Line': ('TM', 'Tokuden Main Line', 'Tokuden Main Line'),
    'Toukai Main Line': ('TK', 'Toukai Main Line', 'Toukai Main Line'),
    'Yometsu Main Line': ('YM', 'Yometsu Main Line', 'Yometsu Main Line'),
    'Matsubara Electric Railway': ('ME', 'Matsubara Electric Railway', 'Matsubara Electric Railway'),
    'Matsubara Electric Railway Senri Line': ('MS', 'Matsubara Senri Line', 'Matsubara Electric Railway Senri Line'),
    'Sugitetsu Main Line': ('SG', 'Sugitetsu Main Line', 'Sugitetsu Main Line'),
    'Sanshi Mikami Line': ('SK', 'Sanshi Mikami Line', 'Sanshi Mikami Line'),
    'Tokuden Airport Express Line': ('TX', 'Tokuden Airport Express', 'Tokuden Airport Express Line'),
    'Gomyo Railway Dogo Line': ('GD', 'Gomyo Dogo Line', 'Gomyo Railway Dogo Line'),
    'Gomyo Railway Gomyo Line': ('GG', 'Gomyo Gomyo Line', 'Gomyo Railway Gomyo Line'),
    'Yometetsu Hijikawa Line': ('YH', 'Yometetsu Hijikawa Line', 'Yometetsu Hijikawa Line'),
    'Fukuden Fukushima Airport Line': ('DA', 'Fukuden Fukushima Airport Line', 'Fukuden Fukushima Airport Line'),
    'Akitetsu Asahi Line Connector': ('AS', 'Akitetsu Asahi Connector', 'Akitetsu Asahi Line Connector'),
    'Tokuden Sakae Line': ('TS', 'Tokuden Sakae Line', 'Tokuden Sakae Line'),
}

# ============================================================
# UTILITY FUNCTIONS
# ============================================================

def haversine(lat1, lon1, lat2, lon2):
    """Calculate Haversine distance in km between two points."""
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

def strip_letter_tag(name):
    """Remove (X) suffix from station names, e.g. 'Kamiya-cho (M)' -> 'Kamiya-cho'"""
    return re.sub(r'\s*\([A-Z]\)\s*$', '', name)

def format_metro_link(line_code):
    """Format a metro line transfer link."""
    display, wiki = METRO_LINE_LINKS.get(line_code, (line_code, line_code))
    if display == wiki:
        return f"[[{wiki}]]"
    else:
        return f"[[{wiki}|{display}]]"

def format_coord(lat, lon):
    """Format coordinates as {{coord|LAT|LON|display=inline}}"""
    return f"{{{{coord|{lat:.5f}|{lon:.5f}|display=inline}}}}"

def format_ward(ward):
    """Format ward name as wiki link."""
    if not ward or ward == '':
        return ''
    # Special cases: cities outside Okami that are not wards
    if ward in ('Tobe',):
        return f'[[{ward}]]'
    # Default: ward within Okami
    return f'[[{ward} Ward, Okami|{ward}]]'

# ============================================================
# BUILD TRANSFER MAP
# ============================================================

def build_transfer_map(data):
    """
    Build a map: metro_station_code -> dict of {sort_key: transfer_string}.
    """
    transfers = {}

    # --- 1. Metro-to-Metro transfers (by coordinate matching) ---
    metro_stations = []
    for line_code, stations in data['metro'].items():
        for st in stations:
            metro_stations.append({
                'line_code': line_code,
                'code': st['code'],
                'name': strip_letter_tag(st['name_en']),
                'lat': st['lat'],
                'lon': st['lon'],
                'sequence': st['sequence'],
            })

    threshold_km = 0.3
    for i, st1 in enumerate(metro_stations):
        for j, st2 in enumerate(metro_stations):
            if i >= j:
                continue
            dist = haversine(st1['lat'], st1['lon'], st2['lat'], st2['lon'])
            if dist < threshold_km:
                link1 = format_metro_link(st2['line_code'])
                link2 = format_metro_link(st1['line_code'])

                if st1['code'] not in transfers:
                    transfers[st1['code']] = {}
                key = f"metro_{st2['line_code']}"
                if key not in transfers[st1['code']]:
                    transfers[st1['code']][key] = f"{{{{rint|okami|{st2['line_code']}}}}} {link1}"

                if st2['code'] not in transfers:
                    transfers[st2['code']] = {}
                key = f"metro_{st1['line_code']}"
                if key not in transfers[st2['code']]:
                    transfers[st2['code']][key] = f"{{{{rint|okami|{st1['line_code']}}}}} {link2}"

    # --- 2. OR/Private-to-Metro transfers (from hub_info) ---
    def parse_hub_info_for_metro(hub_info, source_line_name, source_type):
        if not hub_info:
            return []
        results = []
        metro_matches = re.findall(r'Metro:\s*([A-Z]\d{2})\s+([^;]+?)(?:\s+\d+\.\d+km)?(?:;|$)', hub_info)
        for metro_code, metro_name in metro_matches:
            metro_code = metro_code.strip()
            if source_type == 'or':
                or_info = OR_LINE_MAP.get(source_line_name)
                if or_info:
                    rint_code, display_name, wiki_name = or_info
                    transfer_str = f"{{{{rint|or|{rint_code}}}}} [[{wiki_name}]]"
                    results.append((metro_code, f"or_{source_line_name}", transfer_str))
            elif source_type == 'private':
                priv_info = PRIVATE_LINE_MAP.get(source_line_name)
                if priv_info:
                    rint_code, display_name, wiki_name = priv_info
                    transfer_str = f"{{{{rint|private|{rint_code}}}}} [[{wiki_name}]]"
                    results.append((metro_code, f"private_{source_line_name}", transfer_str))
        return results

    # Process OR lines
    for line_name, line_data in data['or'].items():
        for st in line_data.get('stations', []):
            hub_info = st.get('hub_info', '')
            if not hub_info:
                continue
            metro_refs = parse_hub_info_for_metro(hub_info, line_name, 'or')
            for metro_code, sort_key, transfer_str in metro_refs:
                if metro_code not in transfers:
                    transfers[metro_code] = {}
                transfers[metro_code][sort_key] = transfer_str

            # Parse Shinkansen references
            shinkansen_matches = re.findall(r'Shinkansen:\s*([^;]+?)(?:;|$)', hub_info)
            for shinkansen_name in shinkansen_matches:
                shinkansen_name = shinkansen_name.strip()
                metro_matches = re.findall(r'Metro:\s*([A-Z]\d{2})\s+', hub_info)
                for metro_code in metro_matches:
                    if metro_code not in transfers:
                        transfers[metro_code] = {}
                    transfers[metro_code][f"shinkansen_{shinkansen_name}"] = f"[[Harujima Shinkansen]]"

    # Process Private lines
    for line_name, line_data in data['private'].items():
        for st in line_data.get('stations', []):
            hub_info = st.get('hub_info', '')
            if not hub_info:
                continue
            metro_refs = parse_hub_info_for_metro(hub_info, line_name, 'private')
            for metro_code, sort_key, transfer_str in metro_refs:
                if metro_code not in transfers:
                    transfers[metro_code] = {}
                transfers[metro_code][sort_key] = transfer_str

    # --- 3. OR-to-OR transfers that affect metro stations ---
    for line_name, line_data in data['or'].items():
        for st in line_data.get('stations', []):
            hub_info = st.get('hub_info', '')
            if not hub_info:
                continue
            hub_matches = re.findall(r'HUB:\s*(OR [^;]+?)(?:\s*$|;)', hub_info)
            for hub_line_name in hub_matches:
                hub_line_name = hub_line_name.strip()
                if hub_line_name in OR_LINE_MAP and hub_line_name != line_name:
                    metro_matches = re.findall(r'Metro:\s*([A-Z]\d{2})\s+', hub_info)
                    for metro_code in metro_matches:
                        if metro_code not in transfers:
                            transfers[metro_code] = {}
                        or_info = OR_LINE_MAP.get(hub_line_name)
                        if or_info:
                            rint_code, display_name, wiki_name = or_info
                            transfers[metro_code][f"or_{hub_line_name}"] = f"{{{{rint|or|{rint_code}}}}} [[{wiki_name}]]"

    # --- 4. Shinkansen transfers via coordinate matching ---
    # Some OR stations with Shinkansen transfers don't have explicit Metro references
    # but are near metro stations. Add Shinkansen transfers to those metro stations.
    for line_name, line_data in data['or'].items():
        for st in line_data.get('stations', []):
            hub_info = st.get('hub_info', '')
            if not hub_info or 'Shinkansen' not in hub_info:
                continue
            # Check if this OR station is near any metro station
            for line_code, stations in data['metro'].items():
                for ms in stations:
                    dist = haversine(st['lat'], st['lon'], ms['lat'], ms['lon'])
                    if dist < 0.3:
                        if ms['code'] not in transfers:
                            transfers[ms['code']] = {}
                        transfers[ms['code']]['shinkansen'] = '[[Harujima Shinkansen]]'

    return transfers


# ============================================================
# GENERATE STATION TABLE
# ============================================================

def generate_station_table(line_code, stations, transfers, line_name):
    """Generate the station table for a metro line."""

    color = line_code

    # Calculate distances
    distances = []
    total_dist = 0.0
    for i, st in enumerate(stations):
        if i == 0:
            distances.append(0.0)
        else:
            prev = stations[i-1]
            d = haversine(prev['lat'], prev['lon'], st['lat'], st['lon'])
            total_dist += d
            distances.append(round(d, 1))
    total_distances = []
    running = 0.0
    for d in distances:
        running += d
        total_distances.append(round(running, 1))

    # Group consecutive stations by ward for rowspan
    ward_groups = []
    i = 0
    while i < len(stations):
        ward = stations[i].get('ward', '')
        j = i
        while j < len(stations) and stations[j].get('ward', '') == ward:
            j += 1
        ward_groups.append((i, j, ward))
        i = j

    # Build table
    lines = []

    # Table header
    lines.append('{| class="wikitable" style="text-align:center; font-size:95%;"')
    lines.append(f'! rowspan="2" style="border-bottom:3px solid #{{{{Okami Metro color|{color}}}}};" | No.')
    lines.append(f'! rowspan="2" style="border-bottom:3px solid #{{{{Okami Metro color|{color}}}}};" | Station Name')
    lines.append(f'! rowspan="2" style="border-bottom:3px solid #{{{{Okami Metro color|{color}}}}};" | Japanese')
    lines.append(f'! colspan="2" style="border-bottom:3px solid #{{{{Okami Metro color|{color}}}}};" | Distance (km)')
    lines.append(f'! rowspan="2" style="border-bottom:3px solid #{{{{Okami Metro color|{color}}}}};" | Transfers')
    lines.append(f'! rowspan="2" style="border-bottom:3px solid #{{{{Okami Metro color|{color}}}}};" | Location')
    lines.append(f'! rowspan="2" style="border-bottom:3px solid #{{{{Okami Metro color|{color}}}}};" | Coordinates')
    lines.append('|-')
    lines.append(f'! style="border-bottom:3px solid #{{{{Okami Metro color|{color}}}}};" | Between')
    lines.append(f'! style="border-bottom:3px solid #{{{{Okami Metro color|{color}}}}};" | Total')

    # Station rows
    for group_idx, (start, end, ward) in enumerate(ward_groups):
        for idx in range(start, end):
            st = stations[idx]
            seq = st['sequence']
            name = strip_letter_tag(st['name_en'])
            jp_name = st['name_jp']
            lat = st['lat']
            lon = st['lon']

            # Distance
            if idx == 0:
                between = "-"
            else:
                between = f"{distances[idx]:.1f}"
            total = f"{total_distances[idx]:.1f}"

            # Transfers
            transfer_list = transfers.get(st['code'], {})
            if transfer_list:
                sorted_transfers = sorted(transfer_list.items(), key=lambda x: (
                    0 if x[0].startswith('metro_') else
                    1 if x[0].startswith('or_') else
                    2 if x[0].startswith('private_') else
                    3 if x[0].startswith('shinkansen_') else
                    4
                ))
                transfer_str = "<br>".join([t[1] for t in sorted_transfers])
            else:
                transfer_str = ""

            # Location (ward) with rowspan
            ward_link = format_ward(ward)
            if idx == start and end > start + 1:
                location_cell = f'| rowspan="{end - start}" style="vertical-align:top;" | {ward_link}'
            elif idx == start:
                location_cell = f'| {ward_link}'
            else:
                location_cell = None  # Covered by rowspan

            # Build row
            lines.append('|-')
            lines.append(f'| {{{{OMSN|{line_code}|{seq:02d}}}}}')
            lines.append(f'| [[{name} Station|{name}]]')
            lines.append(f'| {jp_name}')
            lines.append(f'| {between}')
            lines.append(f'| {total}')
            lines.append(f'| {transfer_str}')
            if location_cell:
                lines.append(location_cell)
            lines.append(f'| {format_coord(lat, lon)}')

    lines.append('|-')
    lines.append('|}')

    return '\n'.join(lines)


# ============================================================
# UPDATE ARTICLE
# ============================================================

def update_article(article_path, line_code, stations, transfers, line_name):
    """Read an article, replace the station table, and write it back."""

    with open(article_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Generate new table
    new_table = generate_station_table(line_code, stations, transfers, line_name)

    # Find the existing station table in the article
    table_pattern = re.compile(r'\{\| class="wikitable"[^\n]*\n.*?\n\|\}', re.DOTALL)
    tables = list(table_pattern.finditer(content))

    if not tables:
        # No table found - this is a stub article
        # Insert a Station List section before ==See also==
        see_also_pattern = re.compile(r'\n(==\s*See also\s*==)', re.IGNORECASE)
        match = see_also_pattern.search(content)
        if match:
            station_list_section = f"\n==Station List==\n\nAll stations are located in [[Okami]] and surrounding municipalities.\n\n{new_table}\n"
            content = content[:match.start()] + station_list_section + content[match.start():]
        else:
            # Insert before categories
            cat_pattern = re.compile(r'\n(\[\[Category:)', re.IGNORECASE)
            match = cat_pattern.search(content)
            if match:
                station_list_section = f"\n==Station List==\n\nAll stations are located in [[Okami]] and surrounding municipalities.\n\n{new_table}\n"
                content = content[:match.start()] + station_list_section + content[match.start():]
            else:
                # Append at end
                content += f"\n\n==Station List==\n\nAll stations are located in [[Okami]] and surrounding municipalities.\n\n{new_table}\n"
    else:
        # Find the station table (the one with OMSN or Station Name)
        station_table = None
        for table_match in tables:
            table_content = table_match.group(0)
            if 'OMSN' in table_content or 'Station Name' in table_content or 'station' in table_content.lower():
                station_table = table_match
                break

        if not station_table:
            station_table = tables[0]

        # Replace the table
        content = content[:station_table.start()] + new_table + content[station_table.end():]

    # Write the updated article
    with open(article_path, 'w', encoding='utf-8') as f:
        f.write(content)

    return True


# ============================================================
# MAIN
# ============================================================

def main():
    print("Loading JSON data...")
    with open(JSON_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)

    print("Building transfer map...")
    transfers = build_transfer_map(data)

    # Print transfer summary
    print(f"\nTransfer map summary:")
    for code in sorted(transfers.keys()):
        print(f"  {code}: {list(transfers[code].keys())}")

    print("\n" + "="*60)
    print("Updating articles...")
    print("="*60)

    for line_code, (line_name, filename, alt_filename) in METRO_LINES.items():
        print(f"\n--- {line_name} (Line {line_code}) ---")

        # Get station data
        stations = data['metro'].get(line_code, [])
        print(f"  Stations: {len(stations)}")

        # Find article file
        article_path = os.path.join(ARTICLES_DIR, filename)
        if not os.path.exists(article_path) and alt_filename:
            article_path = os.path.join(ARTICLES_DIR, alt_filename)

        if not os.path.exists(article_path):
            print(f"  ERROR: Article file not found: {filename}")
            continue

        # Update article
        success = update_article(article_path, line_code, stations, transfers, line_name)
        if success:
            print(f"  Updated: {os.path.basename(article_path)}")
        else:
            print(f"  FAILED to update: {os.path.basename(article_path)}")

    print("\nDone!")


if __name__ == '__main__':
    main()
