import requests, json, sys

sys.stdout.reconfigure(encoding='utf-8')
api_url = "https://talod.miraheze.org/w/api.php"
headers = {"User-Agent": "AntigravityBot/1.0 (Letta Takeru Sync)"}

# Query live wiki for emperor-related articles
titles = [
    "List of Emperors of Okaiken", "Emperor of Okaiken", "List of Prime Ministers of Okaiken",
    "List of Prime Ministers of Okaiken by time in office", "Sanese Era Names"
]
r = requests.get(api_url, headers=headers, params={
    "action": "query",
    "titles": "|".join(titles),
    "prop": "info|revisions",
    "rvprop": "ids|timestamp|size",
    "format": "json"
})
for p in r.json().get("query", {}).get("pages", {}).values():
    print(f"Title: {p['title']} | ID: {p.get('pageid')} | Rev: {p.get('revisions', [{}])[0].get('revid')} | Size: {p.get('revisions', [{}])[0].get('size')}")
