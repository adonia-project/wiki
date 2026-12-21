import requests, json, sys

sys.stdout.reconfigure(encoding='utf-8')
api_url = "https://talod.miraheze.org/w/api.php"
headers = {"User-Agent": "AntigravityBot/1.0 (Letta Takeru Sync)"}

for title in ["List of Emperors of Okaiken", "List of Prime Ministers of Okaiken", "List of Prime Ministers of Okaiken by time in office"]:
    r = requests.get(api_url, headers=headers, params={
        "action": "query",
        "titles": title,
        "prop": "revisions",
        "rvprop": "content",
        "rvslots": "main",
        "format": "json"
    })
    page = list(r.json()["query"]["pages"].values())[0]
    content = page["revisions"][0]["slots"]["main"]["*"]
    fname = "live_" + title.replace(" ", "_") + ".mediawiki"
    with open(f"B:/02_GIT CONNECTED/wiki/{fname}", "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Saved {fname} ({len(content)} chars)")
