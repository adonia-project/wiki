import json, io, urllib.request, urllib.parse, http.cookiejar
API = "https://talod.miraheze.org/w/api.php"
UA = "Takeru-Sync/1.0 (Letta Code; talod.miraheze.org)"
cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def api(params, post=False):
    if post:
        req = urllib.request.Request(API, data=urllib.parse.urlencode(params).encode(), headers={"User-Agent": UA})
    else:
        req = urllib.request.Request(API + "?" + urllib.parse.urlencode(params), headers={"User-Agent": UA})
    return json.loads(op.open(req).read().decode())
cfg = json.load(io.open("sync_config.json", encoding="utf-8-sig"))["wiki"]
tok = api({"action":"query","meta":"tokens","type":"login","format":"json"})["query"]["tokens"]["logintoken"]
res = api({"action":"login","lgname":cfg["bot_username"],"lgpassword":cfg["bot_password"],"lgtoken":tok,"format":"json"}, post=True)
assert res["login"]["result"] == "Success", res
titles = ["Alwana","Tamazgha","Adonian Community Resolution 4934","Adonian Community Resolution 4935",
          "Adonian Community Resolution 4936","Adonian Community Resolution 4937",
          "Adonian Community Resolution 4938","Adonian Community Resolution 4939",
          "Adonian Community Resolution 4940"]
import re
for t in titles:
    q = api({"action":"query","prop":"revisions","titles":t,"rvprop":"content|ids","rvslots":"main","format":"json"})
    pg = list(q["query"]["pages"].values())[0]
    if "missing" in pg:
        print(t, "-> MISSING"); continue
    rev = pg["revisions"][0]
    fn = "pulls/2026-10-24_wolffrea/pull_" + re.sub(r"[^A-Za-z0-9]+","_",t) + ".txt"
    io.open(fn, "w", encoding="utf-8", newline="\n").write(rev["slots"]["main"]["*"])
    print(t, "-> rev", rev["revid"], len(rev["slots"]["main"]["*"]), "chars")
