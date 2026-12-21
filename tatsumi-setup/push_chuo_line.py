#!/usr/bin/env python3
"""
Update and push the Chūō Line (Okami) wiki article to TALOD Miraheze.
"""

import json
import re
import requests
import math
import sys

# ─── File paths ───────────────────────────────────────────────────────────────
WIKI_PRE_EDIT = r"B:\02_GIT CONNECTED\wiki\tatsumi-setup\wiki_pre_edit\Chuō_Line_Okami.mediawiki"
GIS_DATA = r"B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json"
SYNC_CONFIG = r"B:\02_GIT CONNECTED\wiki\sync_config.json"

# ─── Line code maps ───────────────────────────────────────────────────────────
METRO_LINE_NAMES = {
    "A": "Asahi Line",
    "B": "Nanboku Line",
    "C": "Chuo Line",
    "D": "Tedorigawa Line",
    "G": "Tokushige Line",
    "H": "Hitotsubashi Line",
    "I": "Imaichi Line",
    "K": "Tokuyama Line",
    "M": "Miyoshi Line",
    "N": "Nagata Line",
    "P": "Nankō Port Town Line",
    "S": "Shitayanagi Line",
    "T": "Tozai Line",
}

# OR line code → wiki link name
OR_LINE_NAMES = {
    "O": "OR Main Line",
    "L": "OR Okami Loop Line",
    "F": "OR Fukushima Line",
    "W": "OR Iwashi Line",
    "Y": "OR Iyo Line",
    "Q": "OR Okazaki Line",
    "J": "OR Yamagata Line",
    "E": "OR Ishite Line",
    "U": "OR Kurose Line",
    "V": "OR Minato Line",
    "R": "OR Nishi-Harujima Main Line",
    "X": "OR Nishi-Harujima Main Line (Fukushima - Shinagawa)",
    "Z": "OR Okami-Tobu Line",
    "B": "OR Raisakura Line",
    "D": "OR Hazu Line",
}

# Private line code → wiki link name
PRIVATE_LINE_NAMES = {
    "AK": "Akitetsu Akita Line",
    "AN": "Akitetsu Naraha Line",
    "AY": "Akitetsu Yunohara Line",
    "FK": "Fukukyu Fukushima Line",
    "FT": "Fukukyu Tomioka Line",
    "OT": "Okaden Toyohama Line",
    "OO": "Okaden Okazaki Line",
    "SM": "Sanshi Main Line",
    "TM": "Tokuden Main Line",
    "TK": "Toukai Main Line",
    "YM": "Yometsu Main Line",
    "ME": "Matsubara Electric Line",
    "MS": "Matsubara Senri Line",
    "SG": "Sugitetsu Main Line",
    "SK": "Sanshi Mikami Line",
    "TX": "Tokuden Airport Express",
    "GD": "Gomyo Dogo Line",
    "GG": "Gomyo Gomyo Line",
    "YH": "Yometetsu Hijikawa Line",
}

# Coordinate matching threshold (degrees)
# ~0.002 deg ≈ 200 m
COORD_THRESHOLD = 0.0025


def haversine_deg(lat1, lon1, lat2, lon2):
    """Rough distance in degrees (good enough for threshold comparison)."""
    return math.sqrt((lat1 - lat2) ** 2 + (lon1 - lon2) ** 2)


def strip_letter_tag(name):
    """Remove trailing (X) suffix from station names, e.g. 'Kinsuta-cho (C)' → 'Kinsuta-cho'."""
    return re.sub(r'\s*\([A-Z]{1,3}\)\s*$', '', name)


def load_gis_data():
    """Load the full GIS JSON and return a flat list of all non-C stations with line info."""
    with open(GIS_DATA, "r", encoding="utf-8") as f:
        data = json.load(f)

    all_stations = []  # list of dicts: {lat, lon, name_en, line_code, line_name, line_type, station_code}

    # ── Metro ──
    for line_code, stations in data.get("metro", {}).items():
        if line_code == "C":
            continue  # skip C line itself
        line_name = METRO_LINE_NAMES.get(line_code, f"Line {line_code}")
        for s in stations:
            all_stations.append({
                "lat": s["lat"],
                "lon": s["lon"],
                "name_en": s["name_en"],
                "station_code": s["code"],
                "line_code": line_code,
                "line_name": line_name,
                "line_type": "metro",
            })

    # ── OR ──
    for line_key, line_data in data.get("or", {}).items():
        line_code = line_data.get("code", "")
        line_name = OR_LINE_NAMES.get(line_code, line_key)
        for s in line_data.get("stations", []):
            if "lat" not in s or s.get("lat") is None:
                continue
            all_stations.append({
                "lat": s["lat"],
                "lon": s["lon"],
                "name_en": s["name_en"],
                "station_code": s.get("code", ""),
                "line_code": line_code,
                "line_name": line_name,
                "line_type": "or",
            })

    # ── Private ──
    for line_key, line_data in data.get("private", {}).items():
        line_code = line_data.get("code", "")
        line_name = PRIVATE_LINE_NAMES.get(line_code, line_key)
        for s in line_data.get("stations", []):
            if "lat" not in s or s.get("lat") is None:
                continue
            all_stations.append({
                "lat": s["lat"],
                "lon": s["lon"],
                "name_en": s["name_en"],
                "station_code": s.get("code", ""),
                "line_code": line_code,
                "line_name": line_name,
                "line_type": "private",
            })

    return data, all_stations


def find_transfers_for_all_c_stations(c_stations, all_stations):
    """For each non-C station, find the CLOSEST C station within threshold.
    Returns a dict: c_station_index -> list of transfer stations (deduplicated by line)."""
    # Map: c_station_index -> { (line_type, line_code, line_name): station_dict }
    c_transfers = {i: {} for i in range(len(c_stations))}

    for s in all_stations:
        best_dist = float('inf')
        best_idx = -1
        for i, cs in enumerate(c_stations):
            dist = haversine_deg(cs["lat"], cs["lon"], s["lat"], s["lon"])
            if dist <= COORD_THRESHOLD and dist < best_dist:
                best_dist = dist
                best_idx = i
        if best_idx >= 0:
            key = (s["line_type"], s["line_code"], s["line_name"])
            # Only keep the closest station for each line at each C station
            if key not in c_transfers[best_idx] or \
               haversine_deg(c_stations[best_idx]["lat"], c_stations[best_idx]["lon"],
                            s["lat"], s["lon"]) < \
               haversine_deg(c_stations[best_idx]["lat"], c_stations[best_idx]["lon"],
                            c_transfers[best_idx][key]["lat"], c_transfers[best_idx][key]["lon"]):
                c_transfers[best_idx][key] = s

    # Convert dicts to lists
    return {i: list(stations.values()) for i, stations in c_transfers.items()}


def format_transfer(s):
    """Format a single transfer entry for the wiki table."""
    if s["line_type"] == "metro":
        code = s["station_code"]
        # Parse the line letter and number from code like "H13"
        m = re.match(r'([A-Z]+)(\d+)', code)
        if m:
            line_letter = m.group(1)
            station_num = m.group(2)
            return f"{{{{OMSN|{line_letter}|{station_num}}}}} [[{s['line_name']}]]"
        else:
            return f"[[{s['line_name']}]]"
    elif s["line_type"] == "or":
        return f"[[{s['line_name']}]]"
    elif s["line_type"] == "private":
        return f"[[{s['line_name']}]]"
    else:
        return f"[[{s['line_name']}]]"


def format_location(ward):
    """Format the Location column: 'Ward-ku, Okami' or 'City, Okami'."""
    if not ward or ward == "":
        return "Okami"
    return f"{ward}-ku, Okami"


def generate_updated_wiki():
    """Read the pre-edit wiki, apply all changes, return the updated text."""
    with open(WIKI_PRE_EDIT, "r", encoding="utf-8") as f:
        wiki_text = f.read()

    data, all_stations = load_gis_data()
    c_stations = data["metro"]["C"]

    # Pre-compute transfers for all C stations using closest-C-station approach
    all_transfers = find_transfers_for_all_c_stations(c_stations, all_stations)

    # ─── A. Infobox changes ──────────────────────────────────────────────────
    wiki_text = wiki_text.replace(
        "| name = {{OMSN|C|00}} Chūō Line",
        "| logo = Okami Metro Chuo line symbol.svg\n| logosize = 50px\n| name = Chūō Line"
    )

    # Fix terminals to use hyphen in Nagata-cho
    wiki_text = wiki_text.replace(
        "| terminals = {{station|Koi}}<br>{{station|Nagatacho}}",
        "| terminals = {{station|Koi}}<br>{{station|Nagata-cho}}"
    )
    wiki_text = wiki_text.replace(
        "| end = [[Nagatacho]]",
        "| end = [[Nagata-cho]]"
    )

    # ─── B-E. Table changes ──────────────────────────────────────────────────
    # Change header
    wiki_text = wiki_text.replace(
        "! # !! Station !! Sanese !! Ward !! Interchange",
        "! # !! Station !! Sanese !! Location !! Interchange"
    )

    # Build the new table rows
    table_rows = []
    for idx, s in enumerate(c_stations):
        seq = s["sequence"]
        code = s["code"]
        # Parse station number from code like "C01"
        m = re.match(r'C(\d+)', code)
        station_num = m.group(1) if m else str(seq)

        # Strip (C) from station name
        name_en = strip_letter_tag(s["name_en"])
        name_jp = s["name_jp"]
        ward = s.get("ward", "")
        location = format_location(ward)

        # Get pre-computed transfers for this C station
        transfers = all_transfers.get(idx, [])
        # Sort transfers: metro first, then OR, then private
        type_order = {"metro": 0, "or": 1, "private": 2}
        transfers.sort(key=lambda t: (type_order.get(t["line_type"], 3), t["line_code"]))

        if transfers:
            transfer_str = "<br>".join(format_transfer(t) for t in transfers)
        else:
            transfer_str = ""

        row = f"| {{{{OMSN|C|{station_num}}}}} || {name_en} || {name_jp} || {location} || {transfer_str}"
        table_rows.append(row)

    # Build the new table
    new_table = '{| class="wikitable sortable" style="margin:auto; text-align:center;"\n'
    new_table += "! # !! Station !! Sanese !! Location !! Interchange\n"
    for i, row in enumerate(table_rows):
        new_table += "|-\n"
        new_table += row + "\n"
    new_table += "|}"

    # Replace the old table
    # Find the table start and end
    table_start = wiki_text.find('{| class="wikitable sortable"')
    if table_start == -1:
        print("ERROR: Could not find table start")
        sys.exit(1)

    # Find table end (the matching |})
    depth = 0
    pos = table_start
    while pos < len(wiki_text):
        if wiki_text[pos:pos+2] == '{|':
            depth += 1
            pos += 2
        elif wiki_text[pos:pos+2] == '|}':
            depth -= 1
            pos += 2
            if depth == 0:
                break
        else:
            pos += 1

    wiki_text = wiki_text[:table_start] + new_table + wiki_text[pos:]

    return wiki_text


def push_to_wiki(article_text):
    """Login to TALOD Miraheze and push the article."""
    with open(SYNC_CONFIG, "r", encoding="utf-8") as f:
        config = json.load(f)

    api_url = config["wiki"]["url"]
    username = config["wiki"]["bot_username"]
    password = config["wiki"]["bot_password"]

    session = requests.Session()
    session.headers.update({"User-Agent": "Takeru-Sync/1.0 (Letta Code)"})

    # Step 1: Get login token
    print("Fetching login token...")
    resp = session.get(api_url, params={
        "action": "query",
        "meta": "tokens",
        "type": "login",
        "format": "json"
    })
    login_token = resp.json()["query"]["tokens"]["logintoken"]
    print(f"  Login token acquired.")

    # Step 2: Login
    print("Logging in...")
    resp = session.post(api_url, data={
        "action": "login",
        "lgname": username,
        "lgpassword": password,
        "lgtoken": login_token,
        "format": "json"
    })
    result = resp.json()
    if result.get("login", {}).get("result") != "Success":
        print(f"  Login failed: {result}")
        sys.exit(1)
    print("  Login successful.")

    # Step 3: Get CSRF token
    print("Fetching CSRF token...")
    resp = session.get(api_url, params={
        "action": "query",
        "meta": "tokens",
        "format": "json"
    })
    csrf_token = resp.json()["query"]["tokens"]["csrftoken"]
    print(f"  CSRF token acquired.")

    # Step 4: Push the article
    print("Pushing article...")
    resp = session.post(api_url, data={
        "action": "edit",
        "title": "Chūō Line (Okami)",
        "text": article_text,
        "summary": "Updated infobox format, table format, transfers",
        "token": csrf_token,
        "format": "json",
        "bot": "1",
    })
    result = resp.json()
    if result.get("edit", {}).get("result") == "Success":
        print("  Article pushed successfully!")
        if "newrevid" in result.get("edit", {}):
            print(f"  New revision ID: {result['edit']['newrevid']}")
    else:
        print(f"  Push failed: {result}")
        sys.exit(1)


if __name__ == "__main__":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    print("=== Chuo Line (Okami) Wiki Update ===\n")

    print("Generating updated wiki text...")
    updated_text = generate_updated_wiki()

    # Save a local copy for verification
    output_path = r"B:\02_GIT CONNECTED\wiki\tatsumi-setup\Chuō_Line_Okami_updated.mediawiki"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(updated_text)
    print(f"  Saved local copy to: {output_path}")

    print("\nPushing to TALOD Miraheze...")
    push_to_wiki(updated_text)

    print("\nDone!")
