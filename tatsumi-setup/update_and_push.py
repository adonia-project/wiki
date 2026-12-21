#!/usr/bin/env python3
"""
Update the Shitayanagi Line wiki article and push to TALOD Miraheze.
"""

import json
import requests

# --- Load files ---
WIKI_PRE = r"B:\02_GIT CONNECTED\wiki\tatsumi-setup\wiki_pre_edit\Shitayanagi_Line.mediawiki"
SUBSET = r"B:\02_GIT CONNECTED\wiki\tatsumi-setup\s_line_subset.json"
CONFIG = r"B:\02_GIT CONNECTED\wiki\sync_config.json"

with open(WIKI_PRE, "r", encoding="utf-8") as f:
    wiki_text = f.read()

with open(SUBSET, "r", encoding="utf-8") as f:
    subset = json.load(f)

with open(CONFIG, "r", encoding="utf-8") as f:
    config = json.load(f)

# --- Build transfers map ---
transfers = subset["transfers"]
stations = subset["stations"]

def format_transfer(t):
    """Format a single transfer entry."""
    if t["type"] == "metro":
        code = t["code"]
        seq = t["seq"]
        wiki_title = t["wiki_title"]
        display = t["display"]
        if wiki_title == display:
            return f"{{{{OMSN|{code}|{seq:02d}}}}} [[{wiki_title}]]"
        else:
            return f"{{{{OMSN|{code}|{seq:02d}}}}} [[{wiki_title}|{display}]]"
    elif t["type"] == "or":
        return f"[[{t['wiki']}]]"
    elif t["type"] == "private":
        return f"[[{t['wiki']}]]"
    else:
        return ""

def format_transfers(seq_num):
    """Format all transfers for a station sequence number."""
    key = str(seq_num)
    if key not in transfers or not transfers[key]:
        return ""
    parts = [format_transfer(t) for t in transfers[key]]
    return "<br>".join(parts)

def format_location(ward):
    """Format ward as 'Ward-ku, Okami'."""
    return f"{ward}-ku, Okami"

# --- Extract original station names from the wiki text (to preserve them, only strip (S)) ---
import re
# Parse original table line by line to extract station names
orig_stations = {}
for line in wiki_text.split("\n"):
    line = line.strip()
    # Match table rows like: | {{OMSN|S|NN}} || StationName || JapaneseName || Ward || Transfers
    m = re.match(r'^\|\s*\{\{OMSN\|S\|(\d+)\}\}\s*\|\|\s*(.*?)\s*\|\|\s*(.*?)\s*\|\|\s*(.*)$', line)
    if m:
        seq_num = int(m.group(1))
        name_en = m.group(2).strip()
        # The Japanese name is group 3, but we need to be careful about || splitting
        # Actually, let's split on || manually
        pass

# Better approach: split on || and extract fields
for line in wiki_text.split("\n"):
    line = line.strip()
    if line.startswith("|") and "{{OMSN|S|" in line and "||" in line:
        # Remove leading | and split on ||
        content = line[1:].strip()
        parts = content.split("||")
        if len(parts) >= 4:
            # First part: {{OMSN|S|NN}}
            first = parts[0].strip()
            m = re.match(r'\{\{OMSN\|S\|(\d+)\}\}', first)
            if m:
                seq_num = int(m.group(1))
                name_en = parts[1].strip()
                name_jp = parts[2].strip()
                orig_stations[seq_num] = {"name_en": name_en, "name_jp": name_jp}

# --- Build the station table rows ---
table_rows = []
for st in stations:
    seq = st["sequence"]
    # Format OMSN code: S01 -> {{OMSN|S|01}}
    omsn = f"{{{{OMSN|S|{seq:02d}}}}}"
    # Use original wiki station name (strip (S) tags), fallback to JSON name
    if seq in orig_stations:
        name_en = orig_stations[seq]["name_en"].replace(" (S)", "")
        name_jp = orig_stations[seq]["name_jp"]
    else:
        name_en = st["name_en"]
        name_jp = st["name_jp"]
    location = format_location(st["ward"])
    interchange = format_transfers(seq)
    table_rows.append(f"| {omsn} || {name_en} || {name_jp} || {location} || {interchange}")

# --- Build the full wiki text ---
# 1. Infobox: replace name line
wiki_text = wiki_text.replace(
    "| name = {{OMSN|S|00}} Shitayanagi Line",
    "| logo = Okami Metro Shitayanagi line symbol.svg\n| logosize = 50px\n| name = Shitayanagi Line"
)

# 2. Table header: Ward -> Location
wiki_text = wiki_text.replace(
    "! # !! Station !! Sanese !! Ward !! Interchange",
    "! # !! Station !! Sanese !! Location !! Interchange"
)

# 3. Replace the entire station table
# Find the table start and end
table_start = wiki_text.index('{| class="wikitable sortable"')
table_end = wiki_text.index("|}", table_start) + 2

# Build new table
new_table = '{| class="wikitable sortable" style="margin:auto; text-align:center;"\n'
new_table += "! # !! Station !! Sanese !! Location !! Interchange\n"
for i, row in enumerate(table_rows):
    new_table += "|-\n"
    new_table += f"{row}\n"
new_table += "|}"

wiki_text = wiki_text[:table_start] + new_table + wiki_text[table_end:]

# --- Push to wiki ---
wiki_cfg = config["wiki"]
api_url = wiki_cfg["url"]
bot_user = wiki_cfg["bot_username"]
bot_pass = wiki_cfg["bot_password"]

S = requests.Session()
S.headers.update({"User-Agent": "Takeru-Sync/1.0 (Letta Code)"})

# Step 1: Get login token
print("Getting login token...")
resp = S.get(api_url, params={
    "action": "query",
    "meta": "tokens",
    "type": "login",
    "format": "json"
})
login_token = resp.json()["query"]["tokens"]["logintoken"]
print(f"  Login token obtained.")

# Step 2: Login
print("Logging in...")
resp = S.post(api_url, data={
    "action": "login",
    "lgname": bot_user,
    "lgpassword": bot_pass,
    "lgtoken": login_token,
    "format": "json"
})
login_result = resp.json()
print(f"  Login result: {login_result.get('login', {}).get('result', 'UNKNOWN')}")
if login_result.get("login", {}).get("result") != "Success":
    print(f"  Full response: {login_result}")
    raise Exception("Login failed!")

# Step 3: Get CSRF token
print("Getting CSRF token...")
resp = S.get(api_url, params={
    "action": "query",
    "meta": "tokens",
    "format": "json"
})
csrf_token = resp.json()["query"]["tokens"]["csrftoken"]
print(f"  CSRF token obtained.")

# Step 4: Edit the page
print("Pushing edit...")
resp = S.post(api_url, data={
    "action": "edit",
    "title": "Shitayanagi Line",
    "text": wiki_text,
    "summary": "Updated infobox format, table format, transfers",
    "token": csrf_token,
    "format": "json",
    "bot": "1"
})
edit_result = resp.json()
print(f"  Edit result: {edit_result.get('edit', {}).get('result', 'UNKNOWN')}")
if edit_result.get("edit", {}).get("result") != "Success":
    print(f"  Full response: {edit_result}")
    raise Exception("Edit failed!")
else:
    print(f"  Page ID: {edit_result['edit'].get('pageid')}")
    print(f"  Content model: {edit_result['edit'].get('contentmodel')}")
    print("  SUCCESS!")

# Save the updated text locally for reference
out_path = r"B:\02_GIT CONNECTED\wiki\tatsumi-setup\wiki_post_edit\Shitayanagi_Line.mediawiki"
import os
os.makedirs(os.path.dirname(out_path), exist_ok=True)
with open(out_path, "w", encoding="utf-8") as f:
    f.write(wiki_text)
print(f"  Saved local copy to {out_path}")
