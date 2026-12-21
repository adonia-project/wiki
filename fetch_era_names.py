import requests, json

headers = {"User-Agent": "AntigravityBot/1.0"}
r = requests.get("https://talod.miraheze.org/w/api.php", headers=headers, params={
    "action": "query",
    "titles": "Sanese Era Names",
    "prop": "revisions",
    "rvprop": "content",
    "rvslots": "main",
    "format": "json"
})
page = list(r.json()["query"]["pages"].values())[0]
content = page["revisions"][0]["slots"]["main"]["*"]

with open("B:/02_GIT CONNECTED/wiki/live_Sanese_Era_Names.mediawiki", "w", encoding="utf-8") as f:
    f.write(content)
print("Saved live_Sanese_Era_Names.mediawiki")
