import sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"C:\Users\Carl\Documents")
from wiki_auth import login, API, get_wikitext

s, csrf = login()

# 1. Varkana religion field
v = get_wikitext(s, "Varkana")
m = re.search(r"\|\s*religion\s*=\s*(.*?)(?=\n\s*\|)", v, re.S)
print("Varkana religion:", (m.group(1).strip()[:300] if m else "n/a"))

# 2. Armazist Connection
a = get_wikitext(s, "Armazist Connection")
print("\n=== Armazist Connection [{} chars] ===".format(len(a or "")))
print((a or "")[:2000])

# 3. Country data template for Svaneti (flag file name)
t = get_wikitext(s, "Template:Country data Svaneti")
print("\n=== Template:Country data Svaneti ===")
print((t or "MISSING")[:600])

# 4. United Kingdom of the Dinarides - lead (history hooks)
u = get_wikitext(s, "United Kingdom of the Dinarides")
print("\n=== UK of the Dinarides [{} chars] ===".format(len(u or "")))
print((u or "")[:1800])

# 5. Kingdom of Kaspia - lead
k = get_wikitext(s, "Kingdom of Kaspia")
print("\n=== Kingdom of Kaspia [{} chars] ===".format(len(k or "")))
print((k or "")[:1200])

# 6. Meleto location map style - check the file description page
r = s.get(API, params={"action": "query", "titles": "File:Location of Meleto.svg",
                       "prop": "imageinfo", "iiprop": "url|extmetadata", "format": "json"}, timeout=30)
pg = list(r.json()["query"]["pages"].values())[0]
if "imageinfo" in pg:
    print("\nLocation of Meleto.svg exists")
