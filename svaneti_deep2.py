import sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"C:\Users\Carl\Documents")
from wiki_auth import login, API, get_wikitext

s, csrf = login()

# ESO article - full
e = get_wikitext(s, "Energy Standard Organization")
print("=== ESO [{} chars] ===".format(len(e or "")))
print((e or "")[:5500])
print("...")

# Varkana infobox fields of interest
v = get_wikitext(s, "Varkana")
for field in ["currency", "religion", "official_languages", "regional_languages",
              "GDP_PPP ", "GDP_PPP_per_capita", "Gini", "government_type",
              "drives_on", "cctld", "time_zone", "calling_code", "leader_name", "legislature"]:
    for m in re.finditer(r"\|\s*" + re.escape(field) + r"\w*\s*=\s*(.*)", v):
        print("Varkana {:28s} = {}".format(field, m.group(1).strip()[:100]))
        break
