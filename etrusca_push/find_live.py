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
n = 0
while True:
    p = {"action":"query","list":"search","srsearch":'insource:"Etrusca" OR insource:"Etruscan"',
         "srlimit":50,"format":"json"}
    if cont: p["sroffset"] = cont
    r = S.get(API, params=p, verify=False).json()
    for h in r.get("query",{}).get("search",[]):
        print(h["title"], h.get("wordcount")); n += 1
    cont = r.get("continue",{}).get("sroffset")
    if not cont: break
print("TOTAL", n)
