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

cont = None
scanned = 0
hits = 0
while True:
    p = {"action":"query","generator":"allpages","gaplimit":50,"gappnamespace":0,
         "prop":"revisions","rvprop":"content","rvslots":"main","format":"json"}
    if cont:
        p["gapcontinue"] = cont[0]; p["continue"] = cont[1]
    r = S.get(API, params=p, verify=False).json()
    pages = r.get("query",{}).get("pages",{})
    for pid, pg in pages.items():
        c = pg.get("revisions",[{}])[0].get("slots",{}).get("main",{}).get("*","")
        scanned += 1
        n = c.lower().count("etrusc")
        if n:
            hits += 1
            print("HIT  %-50s (%d)" % (pg["title"], n))
    c = r.get("continue")
    if not c: break
    cont = (c["gapcontinue"], c["continue"])
print("scanned=%d hits=%d" % (scanned, hits))
