import requests, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import warnings; warnings.filterwarnings('ignore')

API = "https://talod.miraheze.org/w/api.php"
S = requests.Session()
S.headers.update({"User-Agent": "Hiroto-Letta-Agent/1.0 (carl.sotomil42@gmail.com)"})
r = S.get(API, params={"action":"query","meta":"tokens","type":"login","format":"json"}, verify=False).json()
S.post(API, data={"action":"login","lgname":os.environ["TALOD_BOT_USERNAME"],
                  "lgpassword":os.environ["TALOD_BOT_PASSWORD"],
                  "lgtoken":r["query"]["tokens"]["logintoken"],"format":"json"}, verify=False)

titles = [
 "Behavior-and-relationship framework","DATE","Emperor Saito of Mitoyagi","Fumio Gotō",
 "Glossary of Okaiken history","History of Okaiken - GAW DRAFT","Ichirō Hatoyama",
 "Jun'ichirō Okazaki","Junichirō Okazaki","Kiichirō Hiranuma","Makoto Saitō",
 "Masazumi Katō","Pension law in Okaiken","Political extremism in Okaiken",
 "Reijirō Masuko","Reijirō Wakatsuki","Saito Restoration","Sanese Industrial Miracle",
 "Shaming culture in Okaiken","Tago Shōka","Takaaki Katō",
]

for i in range(0, len(titles), 10):
    batch = titles[i:i+10]
    r = S.get(API, params={"action":"query","titles":"|".join(batch),"prop":"revisions",
                           "rvprop":"content","rvslots":"main","format":"json","redirects":""}, verify=False).json()
    for pid, pg in r["query"]["pages"].items():
        if "missing" in pg: print("MISSING", pg["title"]); continue
        c = pg.get("revisions",[{}])[0].get("slots",{}).get("main",{}).get("*","")
        lines = [(n,ln) for n,ln in enumerate(c.split("\n"),1) if "etrusc" in ln.lower()]
        print("=== %s (%d)" % (pg["title"], len(lines)))
        for n,ln in lines:
            print("L%d| %s" % (n, ln.strip()))
        print()
