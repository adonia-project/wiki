import requests, json

headers = {"User-Agent": "AntigravityBot/1.0"}
r = requests.get("https://talod.miraheze.org/w/api.php", headers=headers, params={
    "action": "query",
    "titles": "Sanese Era Names",
    "prop": "revisions",
    "rvprop": "ids|timestamp|user|comment",
    "rvlimit": 5,
    "format": "json"
})
print(json.dumps(r.json(), indent=2))
