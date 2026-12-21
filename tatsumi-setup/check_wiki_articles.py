import sys, json, requests
sys.stdout.reconfigure(encoding='utf-8')

UA = "Takeru-Sync/1.0 (Letta Code auto-sync; contact: carl.sotomil42@gmail.com)"
with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json','r') as f:
    cfg = json.load(f)

S = requests.Session()
S.headers.update({"User-Agent":UA})
rt = S.get(cfg['wiki']['url'], params={"action":"query","meta":"tokens","type":"login","format":"json"})
lt = rt.json()['query']['tokens']['logintoken']
S.post(cfg['wiki']['url'], data={"action":"login","format":"json","lgname":cfg['wiki']['bot_username'],"lgpassword":cfg['wiki']['bot_password'],"lgtoken":lt})

# Check which line articles exist
titles = [
    "OR Main Line","OR Okami Loop Line","OR Iwashi Line","OR Minato Line","OR Okazaki Line",
    "OR Fukushima Line","OR Yamagata Line","OR Iyo Line","OR Hazu Line","OR Raisakura Line",
    "OR Ishite Line","OR Kurose Line","OR Okami-Tobu Line","OR Nishi-Harujima Main Line",
    "Miyoshi Line","Tozai Line (Okami)","Asahi Line","Chuo Line (Okami)","Nanboku Line (Okami)",
    "Tokuyama Line (Okami Metro)","Nagata Line","Imaichi Line","Shitayanagi Line",
    "Tedorigawa Line","Hitotsubashi Line","Tokushige Line","Nanko Port Town Line",
    "Akitetsu Akita Line","Akitetsu Naraha Line","Akitetsu Yunohara Line",
    "Sanshi Main Line","Sanshi Mikami Line",
    "Yometsu Main Line","Yometetsu Hijikawa Line",
    "Fukukyu Fukushima Line","Fukukyu Tomioka Line",
    "Matsubara Electric Railway Main Line","Matsubara Electric Railway Senri Line",
    "Okaden Okazaki Line","Okaden Toyohama Line",
    "Tokuden Main Line","Tokuden Sakae Line","Tokuden Airport Express Line",
    "Toukai Main Line","Sugitetsu Main Line",
    "Gomyo Dogo Line","Gomyo Gomyo Line",
    "Fukuden Fukushima Airport Line",
    # Also check station articles
    "Okami Chuo Station","Minami Okami Station","Otemachi Station","Tama Center Station",
    "Hozumi-Oiwake Station","Kamiyacho Station","Motomachi Station","Kairyugawa Station",
    "Tamade Station","Tobeguchi Station","Yanagimoto Station","Imaichi-Meimon Station",
    "Okami-Tobe Station","Yonezawa Station","Misake Station","Tsukasahama Station",
    "Tedori Meimon Station","Kifune Station","Mugishima Station","National Stadium Station",
    "Inoko Station","Shimo Station","Kitano Station",
]

# Query in batches of 50
exists = []
missing = []
for i in range(0, len(titles), 50):
    batch = titles[i:i+50]
    r = S.get(cfg['wiki']['url'], params={
        "action":"query","format":"json","titles":"|".join(batch),
    })
    pages = r.json()['query']['pages']
    for _, page in pages.items():
        if 'missing' in page:
            missing.append(page['title'])
        else:
            exists.append(page['title'])

print("EXISTS:")
for t in sorted(exists): print(f"  {t}")
print(f"\nMISSING ({len(missing)}):")
for t in sorted(missing): print(f"  {t}")
