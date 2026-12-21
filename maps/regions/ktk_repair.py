#!/usr/bin/env python3
"""KTK station table repair: rebuild from pre-regroup revision with proper row separators."""
import json, re, sys, requests

BASE = r"B:\02_GIT CONNECTED\wiki"
CFG = json.load(open(BASE + r"\sync_config.json", encoding="utf-8-sig"))
API = CFG["wiki"]["url"]
APPLY = "--apply" in sys.argv

S = requests.Session()
S.headers["User-Agent"] = "Takeru-Sync/1.0 (KTK table repair; contact: carlsotomil42)"
r = S.get(API, params={"action":"query","meta":"tokens","type":"login","format":"json"})
S.post(API, data={"action":"login","lgname":CFG["wiki"]["bot_username"],"lgpassword":CFG["wiki"]["bot_password"],
                  "lgtoken":r.json()["query"]["tokens"]["logintoken"],"format":"json"})

def get_csrf():
    return S.get(API, params={"action":"query","meta":"tokens","format":"json"}).json()["query"]["tokens"]["csrftoken"]

# old revision (pre-regroup) for clean source rows
r = S.get(API, params={"action":"query","titles":"KTK","prop":"revisions","rvprop":"ids|content",
                       "rvslots":"main","rvlimit":"2","format":"json","formatversion":"2"}).json()
revs = r["query"]["pages"][0]["revisions"]
old = revs[1]["slots"]["main"]["content"]
live = revs[0]["slots"]["main"]["content"]
print("source rev:", revs[1]["revid"], "| live rev:", revs[0]["revid"])

# --- parse old table ---
start = old.find("!rowspan=3")
tstart = old.rfind("{|", 0, start)
tend = old.find("|}", start)
table = old[tstart:tend]
first_data = table.find("\n|rowspan=6|[[Tokami")
header = table[:first_data]  # includes trailing |- of header block
body = table[first_data+1:]
rows = re.split(r"(?m)^\|-\s*$", body)
rows = [r for r in rows if r.strip()]
print("parsed rows:", len(rows))

prow = {}
for rtext in rows:
    m = re.search(r"\[\[(?:[\w ,]*?Prefecture|Okami Metropolis|Toyozawa Metropolis)\|([\w -]+)\]\]", rtext)
    if not m: print("UNMATCHED ROW:", rtext[:60]); continue
    pname = m.group(1)
    lines = [l for l in rtext.split("\n") if not re.match(r"\|rowspan=\d+\|\[\[", l)]
    prow[pname] = "\n".join(lines).strip("\n")
print("prefecture rows mapped:", len(prow))

ORDER = [
 ("Tokami", ["Okami","Miyagi","Fukushima","Tokuyama","Akita","Iwate","Yamagata","Yonezawa"]),
 ("Urakawa", ["Hirogawa","Ishiwara","Kofu","Okazaki"]),
 ("Ishijima", ["Aizawa","Ogasawara","Gunma","Shiga","Tochigi","Ishijima","Ehime","Noto","Haruno","Shimabara","Kiso","Tachibara","Suzuka"]),
 ("Miseto", ["Toyozawa","Mito","Ise","Mie","Seto"]),
 ("Soma", ["Saitama","Kochi"]),
 ("Nakayagikoshu", ["Kurosaki","Nagayama","Obama","Kagami"]),
 ("Sanzu", ["Okayama","Tosa","Naruto","Shiogami"]),
 ("Nankai", ["Nagato","Sakai","Mizuno","Uruwa","Mutsu","Aomori","Oita","Kii"]),
]
UNBOLD = {"Miyagi": "Shinagawa", "Seto": "Minatojima", "Kochi": "Tsuda"}
BOLD_FIRST = {"Kurosaki": "Kurosaki", "Okayama": "Anjo-Saikawa"}

out = [header.rstrip("\n")]
total = 0
for reg, members in ORDER:
    missing = [m for m in members if m not in prow]
    if missing: print(f"MISSING in {reg}: {missing}")
    total += len(members)
    if out[-1] != "|-": out.append("|-")
    out.append(f"|rowspan={len(members)}|[[{reg} region|{reg}]]")
    for i, pname in enumerate(members):
        block = prow[pname]
        if pname in UNBOLD:
            city = UNBOLD[pname]
            block = block.replace(f"|'''{city} (", f"||{city} (").replace(")'''", ")")
        if pname in BOLD_FIRST:
            city = BOLD_FIRST[pname]
            block = block.replace(f"||{city} (", f"|'''{city} (").replace(")||", ")'''||", 1)
        out.append(block)
        if i < len(members) - 1: out.append("|-")
print("total data rows:", total)
newtable = "\n".join(out) + "\n"

# splice into live text
lstart = live.find("!rowspan=3")
ltstart = live.rfind("{|", 0, lstart)
ltend = live.find("|}", lstart)
newlive = live[:ltstart] + newtable + live[ltend:]

print("=== rebuilt table head ===")
print("\n".join(newtable.split("\n")[:18]))
if APPLY:
    res = S.post(API, data={"action":"edit","title":"KTK","text":newlive,
        "summary":"Repair station table: restore 3-row header, proper row separators, keep 2026 region grouping",
        "token":get_csrf(),"format":"json","bot":"true"}).json()
    print("push:", "ERROR " + res["error"].get("code") if "error" in res else "rev " + str(res["edit"].get("newrevid","?")))
    open(BASE + r"\articles\Countries\Okaiken\KTK.mediawiki", "w", encoding="utf-8", newline="\n").write(newlive)
    print("local written")
