#!/usr/bin/env python3
"""Region cleanup pass: body-prose region refs, categories, navboxes, KTK regroup.
Live-first transforms."""
import json, re, sys, csv, requests

BASE = r"B:\02_GIT CONNECTED\wiki"
CFG = json.load(open(BASE + r"\sync_config.json", encoding="utf-8-sig"))
API = CFG["wiki"]["url"]
APPLY = "--apply" in sys.argv
ART = BASE + r"\articles\Countries\Okaiken"

canon = {}
with open(BASE + r"\maps\regions\rescaled_prefectures.csv", encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        canon[row["name"]] = row["region"]
canon["Okami"] = canon["Okami Metropolis"]; canon["Toyozawa"] = canon["Toyozawa Metropolis"]

S = requests.Session()
S.headers["User-Agent"] = "Takeru-Sync/1.0 (Okaiken region cleanup; contact: carlsotomil42)"
r = S.get(API, params={"action":"query","meta":"tokens","type":"login","format":"json"})
S.post(API, data={"action":"login","lgname":CFG["wiki"]["bot_username"],"lgpassword":CFG["wiki"]["bot_password"],
                  "lgtoken":r.json()["query"]["tokens"]["logintoken"],"format":"json"})
print("logged in")

def get_csrf():
    return S.get(API, params={"action":"query","meta":"tokens","format":"json"}).json()["query"]["tokens"]["csrftoken"]
def fetch(title):
    r = S.get(API, params={"action":"query","titles":title,"prop":"revisions","rvprop":"content",
                           "rvslots":"main","format":"json","formatversion":"2"})
    p = r.json()["query"]["pages"][0]
    return None if "missing" in p else p["revisions"][0]["slots"]["main"]["content"]
def push(title, text, summary):
    res = S.post(API, data={"action":"edit","title":title,"text":text,"summary":summary,
                 "token":get_csrf(),"format":"json","bot":"true"}).json()
    return f"ERROR {res['error'].get('code')}" if "error" in res else "rev " + str(res["edit"].get("newrevid","?"))

TOK = "[[Tokami region|Tokami]]"; MIS = "[[Miseto region|Miseto]]"; SOMA = "[[Soma region|Soma]]"
NKG = "[[Nakayagikoshu region|Nakayagikoshu]]"; SZU = "[[Sanzu region|Sanzu]]"

# literal replacement fixes: title -> [(old, new), ...]
FIXES = {
 "Fukushima Prefecture": [("[[Okami Region]]", TOK), ("[[Category:Okami Region]]", "[[Category:Tokami region]]")],
 "Yamagata Prefecture": [("[[Okami Region]]", TOK), ("[[Category:Okami Region]]", "[[Category:Tokami region]]")],
 "Yonezawa Prefecture": [("[[Okami Region]]", TOK), ("[[Category:Okami Region]]", "[[Category:Tokami region]]")],
 "Iwate Prefecture": [("[[Category:Urakawa Region]]", "[[Category:Tokami region]]")],
 "Seto Prefecture": [("[[Suzuka Region]]", MIS)],
 "Saitama Prefecture": [("[[Mutsu Region]]", SOMA)],
 "Kochi Prefecture": [("[[Soma (Region)|Soma Region]]", SOMA), ("[[Soma (Region)]]", SOMA), ("{{Soma Region}}", "{{Soma region}}")],
 "Kurosaki Prefecture": [("[[Suzuka (Region)|Suzuka Region]]", NKG), ("[[Suzuka (Region)]]", NKG), ("{{Suzuka Region}}", "{{Nakayagikoshu region}}")],
 "Nagayama Prefecture": [("[[Suzuka (Region)|Suzuka Region]]", NKG), ("[[Suzuka (Region)]]", NKG), ("{{Suzuka Region}}", "{{Nakayagikoshu region}}")],
 "Obama Prefecture": [("[[Suzuka (Region)|Suzuka Region]]", NKG), ("[[Suzuka (Region)]]", NKG), ("{{Suzuka Region}}", "{{Nakayagikoshu region}}")],
 "Kagami Prefecture": [("[[Suzuka (Region)|Suzuka Region]]", NKG), ("[[Suzuka (Region)]]", NKG), ("{{Suzuka Region}}", "{{Nakayagikoshu region}}")],
 "Shiogami Prefecture": [("[[Category:Sanzu Region]]", "[[Category:Sanzu region]]")],
 "Naruto Prefecture": [("[[Category:Sanzu Region]]", "[[Category:Sanzu region]]")],
 "Tosa Prefecture": [("[[Category:Sanzu Region]]", "[[Category:Sanzu region]]")],
 "Okayama Prefecture": [("[[Category:Sanzu Region]]", "[[Category:Sanzu region]]")],
 "Okami, Shiogami Prefecture": [("[[Category:Sanzu Region]]", "[[Category:Sanzu region]]")],
 "Okami": [("[[Tokami Region|Tokami]]", TOK)],
 "Nagashima (Okaiken)": [("[[Tokami Region]]", TOK)],
 "Minatojima": [("[[Suzuka (Region)|Suzuka]]", MIS)],
 "Nagayama Confederation": [("[[Suzuka (Region)|Suzuka Region]]", "[[Nakayagikoshu region|Suzuka Region]]")],
 "Mino Province": [("[[Suzuka (Region)|Suzuka Region]]", "[[Nakayagikoshu region|Suzuka Region]]")],
 "Nagato Prefecture": [("{{Nankai Region}}", "{{Nankai region}}")],
 "Mizuno Prefecture": [("{{Nankai Region}}", "{{Nankai region}}")],
 "Uruwa Prefecture": [("{{Nankai Region}}", "{{Nankai region}}")],
 "Mutsu Prefecture": [("{{Nankai Region}}", "{{Nankai region}}")],
 "Sakai Prefecture": [("{{Nankai Region}}", "{{Nankai region}}")],
 "Kii Prefecture": [("{{Nankai Region}}", "{{Nankai region}}")],
 "Oita Prefecture": [("{{Nankai Region}}", "{{Nankai region}}")],
 "Aomori Prefecture": [("{{Nankai Region}}", "{{Nankai region}}")],
}

YAGI_OLD = re.compile(r"Yagikoshu is divided into 24 prefectures, grouped into five historical regions:.*?(?=\n)")
YAGI_NEW = ("Yagikoshu is divided into 19 prefectures, grouped into four [[Regions of Okaiken|regions]]: "
 "[[Miseto region|Miseto]] (northern coast), [[Soma region|Soma]] (western coast), "
 "[[Nakayagikoshu region|Nakayagikoshu]] (central highlands), and [[Nankai region|Nankai]] "
 "(southern and eastern interior, and the Ostrov Islands).")

REGION_ORDER = ["Tokami","Urakawa","Ishijima","Miseto","Soma","Nakayagikoshu","Sanzu","Nankai"]
UNBOLD = ["Shinagawa", "Minatojima", "Tsuda"]
BOLD = ["Kurosaki", "Anjo-Saikawa"]

def regroup_ktk(text, notes):
    # locate the station table
    start = text.find("!rowspan=3")
    tstart = text.rfind("{|", 0, start)
    tend = text.find("|}", start)
    table = text[tstart:tend]
    # split header from rows
    first_sep = table.find("\n|-")
    header = table[:first_sep]
    body = table[first_sep:]
    rows = re.split(r"(?m)^\|-.*$", body)
    rows = [r for r in rows if r.strip()]
    # map each row to its prefecture
    prow = {}
    for r in rows:
        m = re.search(r"\[\[(?:\w[\w ,]*?Prefecture|Okami Metropolis|Toyozawa Metropolis)\|([\w -]+)\]\]", r)
        if not m:
            if "rowspan" in r and "[[" in r:
                m2 = re.search(r"rowspan=\d+\|\[\[", r)
                if m2 and not re.search(r"\|\|[A-Z]", r): continue
        if m:
            pname = m.group(1)
            if pname in canon:
                # strip region cell lines
                lines = [l for l in r.split("\n") if not re.match(r"\|rowspan=\d+\|\[\[", l)]
                prow[pname] = "\n".join(lines)
    missing = [n for n in canon if n not in prow and n not in ("Okami Metropolis","Toyozawa Metropolis")]
    if missing: notes.append(f"KTK MISSING ROWS: {missing}")
    # bold adjustments
    for name in UNBOLD:
        for k in prow:
            if f"'''{name} (" in prow[k]:
                prow[k] = prow[k].replace(f"|'''{name} (", f"||{name} (").replace(f")'''", ")")
    for name in BOLD:
        for k in prow:
            if f"||{name} (" in prow[k] and "'''" not in prow[k].split("||")[1]:
                prow[k] = prow[k].replace(f"||{name} (", f"||'''{name} (").replace(")||", ")'''||", 1)
    # rebuild
    out = [header]
    for reg in REGION_ORDER:
        members = [n for n in prow if canon[n] == reg]
        if not members: continue
        cell = f"|rowspan={len(members)}|[[{reg} region|{reg}]]"
        for i, n in enumerate(members):
            block = prow[n]
            if i == 0: block = cell + "\n" + block.lstrip("\n")
            out.append("|-" + block)
    newtable = "\n".join(out) + "\n"
    notes.append(f"KTK regrouped: " + ", ".join(f"{r}:{sum(1 for n in prow if canon[n]==r)}" for r in REGION_ORDER))
    return text[:tstart] + newtable + text[tend:], notes

SUMMARY = "Region cleanup: 2026 region scheme in prose/categories/navboxes (Regions of Okaiken)"
results = []
for title, reps in FIXES.items():
    live = fetch(title)
    if live is None: results.append((title, "MISSING", "")); continue
    new, notes = live, []
    for old, nw in reps:
        if old in new: new = new.replace(old, nw); notes.append(old[:40])
    if new != live:
        st = push(title, new, SUMMARY) if APPLY else "dry-run"
        if APPLY:
            import os
            lp = ART + "\\" + title + ".mediawiki"
            if os.path.exists(lp):
                open(lp, "w", encoding="utf-8", newline="\n").write(new)
        results.append((title, st, "; ".join(notes[:3])))
    else:
        results.append((title, "NO MATCH", str(reps[0][0])[:40]))

# Yagikoshu sentence
live = fetch("Yagikoshu")
if live:
    new, k = YAGI_OLD.subn(YAGI_NEW, live, count=1)
    if k:
        st = push("Yagikoshu", new, "Region scheme update: 4 canon regions, 19 prefectures") if APPLY else "dry-run"
        if APPLY: open(ART + r"\Yagikoshu.mediawiki", "w", encoding="utf-8", newline="\n").write(new)
        results.append(("Yagikoshu", st, "region sentence"))
    else: results.append(("Yagikoshu", "NO MATCH", "sentence regex"))

# KTK regroup
live = fetch("KTK")
if live:
    new, notes = regroup_ktk(live, [])
    if new != live:
        st = push("KTK", new, "Station table regrouped to 2026 region scheme (Miyagi/Fukushima->Tokami, Seto->Miseto, Suzuka->Ishijima, Saitama->Soma, Sanzu 4->Sanzu, Nakayagikoshu new)") if APPLY else "dry-run"
        if APPLY: open(ART + r"\KTK.mediawiki", "w", encoding="utf-8", newline="\n").write(new)
        results.append(("KTK", st, "; ".join(notes)))
    else: results.append(("KTK", "NO CHANGE", "; ".join(notes)))

for t, st, n in results: print(f"{t}: {st} | {n}")
