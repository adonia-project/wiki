import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.path.insert(0, r"C:\Users\Carl\Documents")
from wiki_auth import login, API, get_wikitext

s, csrf = login()

# 1. Search wiki for all Svaneti mentions
print("=== Wiki search: Svaneti ===")
r = s.get(API, params={"action": "query", "list": "search", "srsearch": "Svaneti",
                       "srlimit": "30", "format": "json"}, timeout=60)
for res in r.json().get("query", {}).get("search", []):
    snippet = res.get("snippet", "").replace('<span class="searchmatch">', "[").replace("</span>", "]")
    print("  {}: {}".format(res["title"], snippet[:120]))
