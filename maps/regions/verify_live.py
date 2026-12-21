import requests
r = requests.get("https://talod.miraheze.org/w/api.php",
                 params={"action": "parse", "page": "Regions of Okaiken", "prop": "text|categories", "format": "json"},
                 headers={"User-Agent": "Takeru-Sync/1.0"}, timeout=30)
d = r.json()["parse"]
html = d["text"]["*"]
print("title:", d["title"])
print("cats:", [c["*"] for c in d.get("categories", [])])
print("has map img:", "Regions of Okaiken.svg" in html)
print("table rows:", html.count("<tr"))
print("red links:", html.count('class="new"'))
print("html len:", len(html))
