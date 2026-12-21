import requests, io, sys, os, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

API = "https://talod.miraheze.org/w/api.php"
S = requests.Session()
S.headers.update({"User-Agent": "Hiroto-Letta-Agent/1.0 (carl.sotomil42@gmail.com)"})

# login
r = S.get(API, params={"action":"query","meta":"tokens","type":"login","format":"json"}, verify=False).json()
token = r["query"]["tokens"]["logintoken"]
S.post(API, data={"action":"login","lgname":os.environ["TALOD_BOT_USERNAME"],
                  "lgpassword":os.environ["TALOD_BOT_PASSWORD"],"lgtoken":token,"format":"json"}, verify=False)

titles = [
 "Timeline of Okaiken history",
 "Kanezane Enoki",
 "Fumihiro Takanaka",
 "Kinmochi Saionji",
 "Kiyokazu Abo",
 "Korekiyo Takahashi",
 "Munenori Mitsui",
 "Shō Konoe",
 "Takanibu Kinoshita",
 "Juichi Miyazaki",
 "Katsuya Okada",
 "Matsu Noba",
 "Shigehara Honda",
 "Quiet Revolution",
 "Constitutional history of Okaiken",
 "Kurosawa Doctrine",
 "The Okami Times",
 "Heitarō Seda",
 "Honda Shogunate",
 "Kenshin Hirota",
 "Kōki Hirota",
 "List of Prime Ministers of Okaiken",
 "Okami Imperial University",
 "Seinosuke Matsuoka",
 "Shishido Hayashi",
 "Shigetsuma Honda",
 "Tadayama Ishida",
 "Toshiro Kurosawa",
 "Okaiken-Nakamizu relations",
 "Okaiken–Nakamizu relations",
 "Great Adonian War",
 "Furusato (Hymn)",
 "Furusato (hymn)",
 "Noto Prefecture",
 "Okaiken-Echia relations",
 "Okaiken–Echia relations",
 "History of Okaiken",
 "Professional Wrestling in Okaiken",
 "Treaty of Arktici",
 "16 July 2026",
]

for i in range(0, len(titles), 50):
    batch = titles[i:i+50]
    r = S.get(API, params={"action":"query","titles":"|".join(batch),
                           "prop":"info","format":"json"}, verify=False).json()
    for pid, pg in r["query"]["pages"].items():
        status = "MISSING" if "missing" in pg else "exists (len=%s)" % pg.get("length")
        print("%-45s %s" % (pg["title"], status))
