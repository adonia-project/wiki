import requests
s = requests.Session(); s.headers.update({"User-Agent": "Takeru-Sync/1.0"})
r = s.get("https://talod.miraheze.org/w/api.php",
          params={"action": "query", "titles": "File:Regions of Okaiken.svg", "prop": "imageinfo",
                  "iiprop": "url|size|mime", "format": "json"}, timeout=30)
pages = r.json()["query"]["pages"]
for pid, pg in pages.items():
    print("pageid:", pid, "title:", pg.get("title"))
    for ii in pg.get("imageinfo", []):
        print("url:", ii["url"]); print("mime:", ii["mime"], "size:", ii["width"], "x", ii["height"])

r2 = s.get("https://talod.miraheze.org/w/api.php",
           params={"action": "parse", "page": "Regions of Okaiken", "prop": "text", "format": "json"}, timeout=30)
html = r2.json()["parse"]["text"]["*"]
import re
for m in re.finditer(r'<figure[^>]*>.*?</figure>|<img[^>]*>', html[:4000]):
    print(m.group(0)[:220])
