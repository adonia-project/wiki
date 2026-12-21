import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"C:\Users\Carl\Documents")
from wiki_auth import login, API, get_wikitext

s, csrf = login()

# 1. Full Treaty of Klow
t = get_wikitext(s, "Treaty of Klow (1947)")
print("=== Treaty of Klow (1947) [{} chars] ===".format(len(t or "")))
if t:
    print(t[:4000])

print()
# 2. Kartophobia Svaneti section
k = get_wikitext(s, "Kartophobia")
print("=== Kartophobia [{} chars] ===".format(len(k or "")))
if k:
    i = k.find("===Svaneti===")
    print(k[i:i+2500] if i >= 0 else "no Svaneti section")

print()
# 3. Existence check for Svaneti-related pages
print("=== Page existence ===")
pages = ["Svaneti", "Flag of Svaneti", "Adygekale", "Svaneti International Airport",
         "Varkana-Svaneti relations", "Varkana–Svaneti relations",
         "Karto–Svanetian Mutual Defense Treaty", "Pizhina Anzour", "Avia Svaneti",
         "Svanetian language", "West Svanetian language", "East Svanetian language",
         "Svaneti national football team", "Republic of Svaneti", "Svanetian people",
         "Mount Fiorio", "Bzedugi", "Energy Standard Organization", "Treaty of Klow (1947)"]
for p in pages:
    r = s.get(API, params={"action": "query", "titles": p, "format": "json"}, timeout=30)
    pg = list(r.json()["query"]["pages"].values())[0]
    print("  {:45s} {}".format(p, "EXISTS" if "missing" not in pg else "missing"))

# 4. File existence
print("=== File existence ===")
for f in ["File:Flag of Svaneti.svg", "File:Flag of Svaneti.png", "File:Seal of Svaneti.png",
          "File:Location of Svaneti.svg", "File:Coat of arms of Svaneti.png",
          "File:Giorgi_Latso_and_Pizhina_Anzour.jpg"]:
    r = s.get(API, params={"action": "query", "titles": f, "prop": "imageinfo",
                           "iiprop": "url|size", "format": "json"}, timeout=30)
    pg = list(r.json()["query"]["pages"].values())[0]
    if "imageinfo" in pg:
        info = pg["imageinfo"][0]
        print("  {:45s} EXISTS {}x{}".format(f, info.get("width", "?"), info.get("height", "?")))
    else:
        print("  {:45s} missing".format(f))
