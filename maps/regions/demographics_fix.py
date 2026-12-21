#!/usr/bin/env python3
"""Demographics of Okaiken canon fix: 2025 census + rescaled prefecture table.
Live-first transform; writes back to both local copies."""
import json, re, sys, time, os, requests

BASE = r"B:\02_GIT CONNECTED\wiki"
CFG = json.load(open(BASE + r"\sync_config.json", encoding="utf-8-sig"))
API = CFG["wiki"]["url"]
USER = CFG["wiki"]["bot_username"]; PWD = CFG["wiki"]["bot_password"]
import csv
CANON_CSV = BASE + r"\maps\regions\rescaled_prefectures.csv"
APPLY = "--apply" in sys.argv

REGION_COLOR = {"Tokami":"c0e0d0","Urakawa":"d0f0c0","Ishijima":"c0d0f0","Miseto":"f0e0c0",
                "Soma":"d0c0f0","Nakayagikoshu":"f0d0c0","Sanzu":"f0c8e0","Nankai":"d0d0d0"}
canon = {}
with open(CANON_CSV, encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        canon[row["iso"]] = {"name": row["name"], "region": row["region"],
            "pop25": int(row["pop2025"]), "pop20": int(row["pop2020"]),
            "change": float(row["change_pct"]), "area": float(row["area_km2"])}

S = requests.Session()
S.headers["User-Agent"] = "Takeru-Sync/1.0 (Okaiken demographics fix; contact: carlsotomil42)"
r = S.get(API, params={"action":"query","meta":"tokens","type":"login","format":"json"})
S.post(API, data={"action":"login","lgname":USER,"lgpassword":PWD,
                  "lgtoken":r.json()["query"]["tokens"]["logintoken"],"format":"json"})
print("logged in")

def get_csrf():
    return S.get(API, params={"action":"query","meta":"tokens","format":"json"}).json()["query"]["tokens"]["csrftoken"]
def fetch(title):
    r = S.get(API, params={"action":"query","titles":title,"prop":"revisions",
                           "rvprop":"content","rvslots":"main","format":"json","formatversion":"2"})
    pages = r.json()["query"]["pages"]
    return None if "missing" in pages[0] else pages[0]["revisions"][0]["slots"]["main"]["content"]
def push(title, text, summary):
    res = S.post(API, data={"action":"edit","title":title,"text":text,"summary":summary,
                 "token":get_csrf(),"format":"json","bot":"true"}).json()
    return f"ERROR {res['error'].get('code')}" if "error" in res else "rev " + str(res["edit"].get("newrevid","?"))

def fmt_change(v):
    return f'<span style="color:{"green" if v>=0 else "red"};">{v:+.2f}%</span>'

def xform_table(text, notes):
    text, k = re.subn(r"! Population<br>\((2025 Est\.|2026)\)", "! Population<br>(2025 Census)", text, count=1)
    if k: notes.append("header")
    blocks = re.split(r"(?m)^\|-.*$", text); seps = re.findall(r"(?m)^\|-.*$", text)
    out = [blocks[0]]; rows = 0
    for bi, block in enumerate(blocks[1:]):
        sep = seps[bi] if bi < len(seps) else "|-"
        m = re.search(r"(?m)^\|\s*(OK-\d\d)\s*$", block)
        if m and m.group(1) in canon:
            c = canon[m.group(1)]; bl = block.split("\n")
            didx = [j for j,l in enumerate(bl) if re.match(r'\|\s*align="right"', l)]
            for j,l in enumerate(bl):
                if re.match(r"\|\s*bgcolor=", l):
                    bl[j] = f"| bgcolor=#{REGION_COLOR[c['region']]}|[[{c['region']}]]"; break
            if len(didx) >= 5:
                bl[didx[0]] = f'| align="right" | {c["pop25"]:,}'
                bl[didx[1]] = f'| align="right" | {c["pop20"]:,}'
                bl[didx[2]] = f'| align="right" | {fmt_change(c["change"])}'
                bl[didx[3]] = f'| align="right" | {c["area"]:,.2f}'
                bl[didx[4]] = f'| align="right" | {c["pop25"]/c["area"]:,.1f}'
                rows += 1
            block = "\n".join(bl)
        out.append(sep + block)
    text = "".join(out); notes.append(f"{rows} rows")
    tot_m = re.search(r"((?:^!.*$\n?)+)(?=^\|\})", text, re.M)
    if tot_m:
        tl = tot_m.group(1).split("\n")
        nums = [j for j,l in enumerate(tl) if re.match(r'!\s*align="right"', l)]
        if len(nums) >= 5:
            tl[nums[0]] = '! align="right" | 89,608,133'
            tl[nums[1]] = '! align="right" | 90,757,004'
            tl[nums[2]] = '! align="right" | <span style="color:red;">-1.27%</span>'
            tl[nums[3]] = '! align="right" | 200,221.94'
            tl[nums[4]] = '! align="right" | 447.5'
            text = text[:tot_m.start()] + "\n".join(tl) + text[tot_m.end():]
            notes.append("totals")
    return text, notes

def xform_demographics(text):
    notes = []
    # infobox headline population
    text, k = re.subn(r"(\{\{decrease\}\}\s*)90,217,335 \(April 2025\)", r"\g<1>89,608,133 (2025 census)", text, count=1)
    if k: notes.append("infobox pop")
    # historical series 2025 row
    text, k = re.subn(r"\|2025 \| 90,217,335", "|2025 | 89,608,133", text, count=1)
    if k: notes.append("hist 2025")
    # vital stats 2024 row -> linear interpolation 2020->2025
    text, k = re.subn(r"(\| 2024\n\| )90,217,335", r"\g<1>89,837,907", text, count=1)
    if k: notes.append("vital 2024->89,837,907 (interp)")
    # 46 -> 48 sectors
    text, k = re.subn(r"divided into 46 administrative sectors", "divided into 48 administrative sectors", text)
    if k: notes.append(f"46->48 x{k}")
    # density prose
    text, k = re.subn(r"450\.6 people per square kilometer", "447.3 people per square kilometer", text)
    if k: notes.append("density prose")
    # census recency prose
    text, k = re.subn(r"census reflects the situation as of 2020", "census reflects the situation as of 2025", text)
    if k: notes.append("census as-of")
    # prefecture table
    text, tn = xform_table(text, notes)
    return text, notes

title = "Demographics of Okaiken"
live = fetch(title)
if live is None:
    print("LIVE PAGE MISSING - fixing local only")
    live = open(BASE + r"\articles\Countries\Okaiken\Demographics of Okaiken.mediawiki", encoding="utf-8-sig").read()
    live = live.replace("\r\n", "\n")
new, notes = xform_demographics(live)
print("transforms:", ", ".join(notes))
if APPLY and notes:
    if fetch(title) is not None:
        print("push:", push(title, new, "2025 census canon: 89,608,133; rescaled prefecture table (Regions of Okaiken scheme)"))
    for p in [BASE + r"\articles\Countries\Okaiken\Demographics of Okaiken.mediawiki",
              BASE + r"\articles\Countries\Okaiken\Demographics\Demographics of Okaiken.mediawiki"]:
        with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(new)
        print("wrote", p)
