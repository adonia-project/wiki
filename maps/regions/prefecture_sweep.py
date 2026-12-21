#!/usr/bin/env python3
"""Prefecture population/region sweep: apply rescaled_prefectures.csv canon to
48 prefecture articles + Prefectures of Okaiken table + Okaiken article table.
Transforms LIVE wikitext (never stale local files). Modes: --dry-run / --apply"""
import json, re, sys, time, csv, os
import requests

BASE = r"B:\02_GIT CONNECTED\wiki"
CFG = json.load(open(BASE + r"\sync_config.json", encoding="utf-8-sig"))
API = CFG["wiki"]["url"]
USER = CFG["wiki"]["bot_username"]
PWD = CFG["wiki"]["bot_password"]
ARTICLES = CFG["sync"]["local_root"] + r"\Countries\Okaiken"
CANON_CSV = BASE + r"\maps\regions\rescaled_prefectures.csv"
APPLY = "--apply" in sys.argv

REGION_COLOR = {"Tokami":"c0e0d0","Urakawa":"d0f0c0","Ishijima":"c0d0f0","Miseto":"f0e0c0",
                "Soma":"d0c0f0","Nakayagikoshu":"f0d0c0","Sanzu":"f0c8e0","Nankai":"d0d0d0"}

def ordinal(n):
    if 10 <= n % 100 <= 20: sfx = "th"
    else: sfx = {1:"st",2:"nd",3:"rd"}.get(n % 10, "th")
    return f"{n}{sfx}"

# ---- load canon ----
canon = {}  # iso -> dict
with open(CANON_CSV, encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        canon[row["iso"]] = {
            "name": row["name"], "region": row["region"],
            "pop25": int(row["pop2025"]), "pop20": int(row["pop2020"]),
            "change": float(row["change_pct"]), "area": float(row["area_km2"]),
        }
ranks = {iso: i+1 for i, iso in enumerate(sorted(canon, key=lambda k: -canon[k]["pop25"]))}
name_to_iso = {c["name"]: iso for iso, c in canon.items()}

def title_for(iso):
    n = canon[iso]["name"]
    return n if n.endswith("Metropolis") else n + " Prefecture"

def local_path_for(iso):
    return os.path.join(ARTICLES, title_for(iso) + ".mediawiki")

# ---- wiki session ----
S = requests.Session()
S.headers["User-Agent"] = "Takeru-Sync/1.0 (Okaiken prefecture sweep; contact: carlsotomil42)"
r = S.get(API, params={"action":"query","meta":"tokens","type":"login","format":"json"})
lt = r.json()["query"]["tokens"]["logintoken"]
S.post(API, data={"action":"login","lgname":USER,"lgpassword":PWD,"lgtoken":lt,"format":"json"})
print(f"logged in as {USER}")

def get_csrf():
    return S.get(API, params={"action":"query","meta":"tokens","format":"json"}).json()["query"]["tokens"]["csrftoken"]

def fetch(title):
    r = S.get(API, params={"action":"query","titles":title,"prop":"revisions",
                           "rvprop":"content","rvslots":"main","format":"json","formatversion":"2"})
    pages = r.json()["query"]["pages"]
    if "missing" in pages[0]: return None
    return pages[0]["revisions"][0]["slots"]["main"]["content"]

def push(title, text, summary):
    r = S.post(API, data={"action":"edit","title":title,"text":text,"summary":summary,
                          "token":get_csrf(),"format":"json","bot":"true"})
    res = r.json()
    if "error" in res: return f"ERROR {res['error'].get('code')}"
    return "rev " + str(res["edit"].get("newrevid", "?"))

# ---- transforms: prefecture article ----
def xform_prefecture(text, iso):
    c = canon[iso]; notes = []
    region_link = f"[[{c['region']} region|{c['region']}]]"
    # 1. region field: find subdivision_typeN =~ region -> set nameN; else insert after subdivision_name1
    tm = list(re.finditer(r"\|\s*subdivision_type(\d+)\s*=\s*(.+)", text))
    done = False
    for m in tm:
        if "region" in m.group(2).lower():
            n = m.group(1)
            new, k = re.subn(r"(\|\s*subdivision_name%s\s*=).*" % n, lambda mm: mm.group(1) + " " + region_link, text, count=1)
            if k: text = new; notes.append(f"region->name{n}"); done = True
            break
    if not done:
        new, k = re.subn(r"(\|\s*subdivision_name1\s*=.*)",
                         r"\1\n| subdivision_type2       = Region\n| subdivision_name2       = " + region_link, text, count=1)
        if k: text = new; notes.append("region added as type2")
        else: notes.append("!! region field NOT placed")
    # 2. population_total
    old_m = re.search(r"\|\s*population_total\s*=\s*([\d,]+)", text)
    old_pop = old_m.group(1) if old_m else None
    text, k = re.subn(r"(\|\s*population_total\s*=)\s*[\d,]+", lambda m: f"{m.group(1)} {c['pop25']}", text, count=1)
    if k: notes.append(f"pop {old_pop}->{c['pop25']:,}")
    # 3. as_of -> 2025
    text, k = re.subn(r"(\|\s*population_as_of\s*=)\s*\S+", r"\g<1> 2025", text, count=1)
    if k: notes.append("as_of->2025")
    # 4. rank
    rk = ordinal(ranks[iso])
    text, k = re.subn(r"(\|\s*population_rank\s*=)\s*\S+", lambda m: f"{m.group(1)} {rk}", text, count=1)
    if k: notes.append(f"rank->{rk}")
    else:
        text, k = re.subn(r"(\|\s*population_as_of\s*=\s*2025)",
                          r"\1\n| population_rank         = " + rk, text, count=1)
        if k: notes.append(f"rank added {rk}")
    # 5. area_total_km2 -> canon (kills duplicate-area bug, fixes auto density)
    text, k = re.subn(r"(\|\s*area_total_km2\s*=)\s*[\d,.]+", lambda m: f"{m.group(1)} {c['area']:.2f}", text, count=1)
    if k: notes.append(f"area->{c['area']:.2f}")
    # 6. hardcoded density
    def dens_repl(m):
        return f"{m.group(1)} {c['pop25']/c['area']:.1f}"
    text, k = re.subn(r"(\|\s*population_density_km2\s*=)\s*[\d,.]+", dens_repl, text, count=1)
    if k: notes.append("density recomputed")
    # 7. body mentions of old population (outside infobox line)
    if old_pop:
        plain = old_pop.replace(",", "")
        comma = f"{int(plain):,}"
        body_new = f"{c['pop25']:,}"
        cnt = 0
        def body_repl(m):
            nonlocal cnt; cnt += 1; return body_new
        lines = text.split("\n")
        for i, ln in enumerate(lines):
            if "population_total" in ln: continue
            ln2 = ln.replace(comma, body_new)
            if ln2 != ln: cnt += 1
            elif plain in ln and len(plain) >= 6:
                ln2 = ln.replace(plain, body_new)
                if ln2 != ln: cnt += 1
            lines[i] = ln2
        text = "\n".join(lines)
        if cnt: notes.append(f"body mentions x{cnt}")
    return text, notes

# ---- transforms: shared table updater ----
def fmt_change(v):
    color = "green" if v >= 0 else "red"
    return f'<span style="color:{color};">{v:+.2f}%</span>'

def xform_table(text, label):
    notes = []
    # header census label
    text, k = re.subn(r"! Population<br>\((2025 Est\.|2026)\)", "! Population<br>(2025 Census)", text, count=1)
    if k: notes.append("header->2025 Census")
    lines = text.split("\n")
    cur_iso = None; changed_rows = 0
    for i, ln in enumerate(lines):
        m = re.match(r"\|\s*(OK-\d\d)\s*$", ln)
        if m: cur_iso = None  # ISO cell is LAST in row; use lookahead instead
    # better: process row blocks split on ^|-
    blocks = re.split(r"(?m)^\|-.*$", text)
    out = [blocks[0]]
    seps = re.findall(r"(?m)^\|-.*$", text)
    for bi, block in enumerate(blocks[1:]):
        sep = seps[bi] if bi < len(seps) else "|-"
        m = re.search(r"(?m)^\|\s*(OK-\d\d)\s*$", block)
        if m and m.group(1) in canon:
            iso = m.group(1); c = canon[iso]
            blines = block.split("\n")
            # find numeric data cells in order
            data_idx = [j for j, l in enumerate(blines) if re.match(r'\|\s*align="right"', l)]
            # region cell
            for j, l in enumerate(blines):
                if re.match(r"\|\s*bgcolor=", l):
                    blines[j] = f"| bgcolor=#{REGION_COLOR[c['region']]}|[[{c['region']}]]"
                    break
            if len(data_idx) >= 5:
                blines[data_idx[0]] = f'| align="right" | {c["pop25"]:,}'
                blines[data_idx[1]] = f'| align="right" | {c["pop20"]:,}'
                blines[data_idx[2]] = f'| align="right" | {fmt_change(c["change"])}'
                blines[data_idx[3]] = f'| align="right" | {c["area"]:,.2f}'
                blines[data_idx[4]] = f'| align="right" | {c["pop25"]/c["area"]:,.1f}'
                changed_rows += 1
            else:
                notes.append(f"!! row {iso} has {len(data_idx)} data cells")
            block = "\n".join(blines)
        out.append(sep + block)
    text = "".join(out)
    notes.append(f"{changed_rows} rows")
    # totals row: last block before |} containing ! align="right"
    tot_m = re.search(r"((?:^!.*$\n?)+)(?=^\|\})", text, re.M)
    if tot_m:
        tot = tot_m.group(1)
        tlines = tot.split("\n")
        nums = [j for j, l in enumerate(tlines) if re.match(r'!\s*align="right"', l)]
        if len(nums) >= 5:
            tlines[nums[0]] = '! align="right" | 89,608,133'
            tlines[nums[1]] = '! align="right" | 90,757,004'
            tlines[nums[2]] = '! align="right" | <span style="color:red;">-1.27%</span>'
            tlines[nums[3]] = '! align="right" | 200,221.94'
            tlines[nums[4]] = '! align="right" | 447.5'
            text = text[:tot_m.start()] + "\n".join(tlines) + text[tot_m.end():]
            notes.append("totals updated")
        else:
            notes.append(f"!! totals has {len(nums)} numeric cells")
    else:
        notes.append("!! totals row not found")
    return text, notes

# ---- main ----
report = []
SUMMARY = "Population/region sweep: rescale to 2025 census (89.6M canon), 2026 region scheme (Regions of Okaiken)"

# 1. prefecture articles
for iso in sorted(canon, key=lambda k: int(k[3:])):
    title = title_for(iso)
    live = fetch(title)
    if live is None:
        report.append(f"MISSING: {title}"); continue
    new, notes = xform_prefecture(live, iso)
    if new == live:
        report.append(f"NOCHANGE: {title} | {notes}"); continue
    if APPLY:
        res = push(title, new, SUMMARY)
        with open(local_path_for(iso), "w", encoding="utf-8", newline="\n") as f: f.write(new)
        report.append(f"PUSHED: {title} ({res}) | {', '.join(notes)}")
        time.sleep(0.5)
    else:
        report.append(f"WOULD PUSH: {title} | {', '.join(notes)}")

# 2. tables
for title in ["Prefectures of Okaiken", "Okaiken"]:
    live = fetch(title)
    if live is None:
        report.append(f"MISSING: {title}"); continue
    new, notes = xform_table(live, title)
    if title == "Okaiken":
        # short region writeup after intro paragraph
        anchor = "The country is divided into 48 administrative sectors"
        para = ("\nThe 48 prefectures are traditionally grouped into eight [[Regions of Okaiken|regions]], which have no governments of their own "
                "but frame census reporting, weather forecasting, regional development funding, and shared cultural identity: [[Tokami region|Tokami]] "
                "and [[Urakawa region|Urakawa]] on [[Harujima]]; [[Ishijima region|Ishijima]] on the central island of the same name; and "
                "[[Miseto region|Miseto]], [[Soma region|Soma]], [[Nakayagikoshu region|Nakayagikoshu]], [[Sanzu region|Sanzu]], and "
                "[[Nankai region|Nankai]] across [[Yagikoshu]] and the western islands. Tokami alone holds some 41 percent of the national population, "
                "while Nankai spans a quarter of the national land area with barely five percent of its people.")
        ai = new.find(anchor)
        if ai >= 0 and "Regions of Okaiken|regions]]" not in new:
            eol = new.find("\n", ai)
            new = new[:eol] + para + new[eol:]
            notes.append("regions paragraph added")
        # infobox density fix
        new, k1 = re.subn(r"(\|\s*population_density_km2\s*=)\s*[\d.]+", r"\g<1> 447.3", new, count=1)
        new, k2 = re.subn(r"(\|\s*population_density_sq_mi\s*=)\s*[\d,.]+", r"\g<1> 1,158.5", new, count=1)
        if k1 or k2: notes.append("infobox density fixed")
    if new == live:
        report.append(f"NOCHANGE: {title} | {notes}"); continue
    if APPLY:
        res = push(title, new, SUMMARY)
        fname = title + ".mediawiki" if title != "Okaiken" else "Okaiken.mediawiki"
        with open(os.path.join(ARTICLES, fname), "w", encoding="utf-8", newline="\n") as f: f.write(new)
        report.append(f"PUSHED: {title} ({res}) | {', '.join(notes)}")
        time.sleep(0.5)
    else:
        report.append(f"WOULD PUSH: {title} | {', '.join(notes)}")

print("\n".join(report))
mode = "apply" if APPLY else "dryrun"
with open(BASE + rf"\maps\regions\sweep_report_{mode}.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(report))
print(f"\nreport saved: sweep_report_{mode}.txt")
