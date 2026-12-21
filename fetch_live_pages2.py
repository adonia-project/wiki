import sys, json, requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
API = "https://talod.miraheze.org/w/api.php"

s = requests.Session()
s.headers.update({"User-Agent": "Takeru-Sync/1.0"})

titles = ["NOPW Wednesday Episode 10", "NOPW Wednesday Episode 12", "NOPW Wednesday Episode 13",
          "NOPW Wednesday Episode 7", "NOPW Wednesday", "Wednesday Night Wrestling"]

r = s.get(API, params={"action": "query", "titles": "|".join(titles), "format": "json"}, timeout=60)
pages = r.json()["query"]["pages"]
print("--- existence ---")
for pid, page in pages.items():
    status = "MISSING" if "missing" in page else ("REDIRECT" if "redirect" in page else "EXISTS")
    print(f"{status:8} | {page.get('title')} (pageid {pid})")

# fetch live Episode 10 content + history
r = s.get(API, params={"action": "query", "prop": "revisions",
                       "rvprop": "ids|timestamp|user|comment|size", "rvlimit": 5,
                       "titles": "NOPW Wednesday Episode 10", "format": "json"}, timeout=60)
pages = r.json()["query"]["pages"]
print("--- Episode 10 history ---")
for pid, page in pages.items():
    for rev in page.get("revisions", []):
        print(f"  revid {rev['revid']} | {rev['timestamp']} | {rev['user']} | size {rev['size']} | {rev.get('comment','')[:90]}")

r = s.get(API, params={"action": "query", "prop": "revisions", "rvprop": "content",
                       "rvslots": "main", "titles": "NOPW Wednesday Episode 10", "format": "json"}, timeout=60)
pages = r.json()["query"]["pages"]
for pid, page in pages.items():
    content = page.get("revisions", [{}])[0].get("slots", {}).get("main", {}).get("*", "")
    with open(r"B:\02_GIT CONNECTED\wiki\_live_NOPW_Wednesday_Episode_10.txt", "w", encoding="utf-8") as f:
        f.write(content)
    print(f"saved {len(content)} chars")
    print("first 400:", content[:400])
