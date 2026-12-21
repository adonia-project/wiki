import sys, io, re, requests
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"C:\Users\Carl\Documents")
from wiki_auth import login, API

s, csrf = login()

# 1. Get all red links from the Echia article (and key history articles)
def redlinks(title):
    r = s.get(API, params={"action": "parse", "page": title, "prop": "links",
                           "format": "json"}, timeout=60)
    links = r.json().get("parse", {}).get("links", [])
    # links have 'exists' key when they exist
    reds = [l["*"] for l in links if "exists" not in l]
    return reds

for title in ["Echia"]:
    reds = redlinks(title)
    print("=== {}: {} red links ===".format(title, len(reds)))
    for r_ in sorted(set(reds)):
        print("  " + r_)
