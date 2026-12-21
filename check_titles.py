import sys, json, requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
API = "https://talod.miraheze.org/w/api.php"

titles = [
    "World Television Championship",
    "NOPW World Television Championship",
    "IGO World Television Championship",
    "Strong Openweight Championship",
    "IGO Strong Openweight Championship",
    "Tama Uso",
    "The Usos",
    "Toyozawa",
    "Toyozawa Municipal Gymnasium",
    "Nagayama",
    "Nagayama Prefecture",
    "Tokuyama",
    "Tokuyama Prefecture",
    "Okami",
    "Okami Metropolitan Gymnasium",
    "Wrestling Summit",
    "Wrestling Summit 2026",
    "Wrestling Summit 2027",
    "Island Invasion Tour",
    "Island Invasion Tour 2026",
    "Kuroshio",
    "NOPW Wednesday Episode 8",
    "NOPW Wednesday Episode 9",
    "NOPW Wednesday Episode 11",
    "G1 Climax 2026",
    "G1 Climax 2026 Day 12",
    "G1 Climax 2026 Final",
    "Yagikoshu",
    "Ishijima",
]

s = requests.Session()
s.headers.update({"User-Agent": "Takeru-Sync/1.0"})

for i in range(0, len(titles), 25):
    batch = titles[i:i+25]
    r = s.get(API, params={"action": "query", "titles": "|".join(batch), "format": "json"}, timeout=60)
    data = r.json()
    pages = data.get("query", {}).get("pages", {})
    for pid, page in pages.items():
        status = "MISSING" if "missing" in page else ("REDIRECT" if "redirect" in page else "EXISTS")
        print(f"{status:8} | {page.get('title')}")
