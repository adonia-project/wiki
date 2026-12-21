import json

# Read the original wiki text
with open(r"B:\02_GIT CONNECTED\wiki\tatsumi-setup\wiki_pre_edit\Tozai_Line_Okami.mediawiki", "r", encoding="utf-8") as f:
    original = f.read()

# Read the subset data
with open(r"B:\02_GIT CONNECTED\wiki\tatsumi-setup\t_line_subset.json", "r", encoding="utf-8") as f:
    data = json.load(f)

stations = data["stations"]
transfers = data["transfers"]

# Build the new infobox (lines 1-21 of original)
# Replace | name = {{OMSN|T|00}} Tozai Line with logo, logosize, name
infobox_lines = [
    "{{Infobox rail line",
    "| logo = Okami Metro Tozai line symbol.svg",
    "| logosize = 50px",
    "| name = Tozai Line",
    "| color = f4a460",
    "| mapcolor = Orange ({{color box|#f4a460|border=darkgray}})",
    "| type = [[Rapid transit]]",
    "| system = [[Okami Metro]]",
    "| status = Operating",
    "| locale = [[Okami]], [[Okaiken]]",
    "| terminals = [[Takanoko]]<br>[[Hojo Daigaku-mae]]",
    "| stations = 64",
    "| start = [[Takanoko]]",
    "| end = [[Hojo Daigaku-mae]]",
    "| open = 1961",
    "| owner = [[Okami Metro Co., Ltd.]]",
    "| operator = [[Okami Metro Co., Ltd.]]",
    "| stock = [[#Rolling stock|6000 series, 2000 series]]",
    "| track gauge = {{RailGauge|sg|allk=on}}",
    "| el = 1,500 V DC [[overhead catenary]]",
    "| length = {{cvt|64.2|km|mi|abbr=on}}",
    "| speed = {{cvt|100|km/h|abbr=on}}",
    "}}",
]

# Build the station table
def format_transfer(t):
    if t["type"] == "metro":
        code = t["code"]
        seq = t["seq"]
        wiki_title = t["wiki_title"]
        display = t["display"]
        seq_str = f"{seq:02d}"
        return f"{{{{OMSN|{code}|{seq_str}}}}} [[{wiki_title}|{display}]]"
    elif t["type"] == "or":
        wiki = t["wiki"]
        return f"[[{wiki}]]"
    elif t["type"] == "private":
        wiki = t["wiki"]
        return f"[[{wiki}]]"
    return ""

def format_transfers(seq_num):
    key = str(seq_num)
    if key not in transfers or not transfers[key]:
        return ""
    parts = [format_transfer(t) for t in transfers[key]]
    return "<br>".join(parts)

def format_location(ward):
    # All wards in Okami city: "Ward-ku, Okami"
    return f"{ward}-ku, Okami"

table_lines = [
    '{| class="wikitable sortable" style="margin:auto; text-align:center;"',
    '! # !! Station !! Sanese !! Location !! Interchange',
]

for st in stations:
    code = st["code"]
    name_en = st["name_en"]
    name_jp = st["name_jp"]
    seq = st["sequence"]
    ward = st["ward"]
    
    # OMSN code: T|NN (zero-padded)
    code_num = f"{seq:02d}"
    omsn = f"{{{{OMSN|T|{code_num}}}}}"
    
    location = format_location(ward)
    interchange = format_transfers(seq)
    
    table_lines.append("|-")
    table_lines.append(f"| {omsn} || {name_en} || {name_jp} || {location} || {interchange}")

table_lines.append("|}")

# Now reconstruct the full wiki text
# Split original into sections: before table, table, after table
# Find the station list section
sections = original.split("== Station list ==")
before_table = sections[0]  # everything up to and including "== Station list =="
after_table = sections[1]   # everything after "== Station list =="

# In after_table, find where the table ends (the |} line)
table_end_idx = after_table.index("|}")
after_table_content = after_table[table_end_idx + 1:]  # everything after the table's |}

# Build the new wiki text
new_text = before_table + "== Station list ==\n\n" + "\n".join(table_lines) + after_table_content

# Replace the infobox
# Find the infobox in new_text and replace it
# The infobox starts with {{Infobox rail line and ends with }} on its own line
# We need to find the }} that closes the infobox (not nested }} inside templates like {{color box|...}})
import re
infobox_start = new_text.index("{{Infobox rail line")
# Find the closing }} of the infobox - it's a line that is exactly "}}"
match = re.search(r'\n\}\}\n', new_text[infobox_start:])
infobox_end = infobox_start + match.end()
new_text = new_text[:infobox_start] + "\n".join(infobox_lines) + "\n" + new_text[infobox_end:]

# Write the output
output_path = r"B:\02_GIT CONNECTED\wiki\tatsumi-setup\wiki_post_edit\Tozai_Line_Okami.mediawiki"
import os
os.makedirs(os.path.dirname(output_path), exist_ok=True)
with open(output_path, "w", encoding="utf-8") as f:
    f.write(new_text)

print("Updated wiki text written to:", output_path)
print("Length:", len(new_text), "chars")
