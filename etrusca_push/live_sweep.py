import requests, io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import warnings; warnings.filterwarnings('ignore')

API = "https://talod.miraheze.org/w/api.php"
UA = {"User-Agent": "Hiroto-Letta-Agent/1.0 (carl.sotomil42@gmail.com)"}
DRY = "--push" not in sys.argv

S = requests.Session(); S.headers.update(UA)
r = S.get(API, params={"action":"query","meta":"tokens","type":"login","format":"json"}, verify=False).json()
S.post(API, data={"action":"login","lgname":os.environ["TALOD_BOT_USERNAME"],
                  "lgpassword":os.environ["TALOD_BOT_PASSWORD"],
                  "lgtoken":r["query"]["tokens"]["logintoken"],"format":"json"}, verify=False)

def B(adj, noun): return [("Etruscan", adj), ("Etrusca", noun)]

# title -> (exact_pairs, blanket_pairs_or_None)
PAGES = {}
def add(title, exact=None, blanket=None):
    PAGES[title] = (exact or [], blanket or [])

# blanket Moselle (1904 alliance / mediator / corridor / peace initiative)
for t in ["Fumihiro Takanaka","Kinmochi Saionji","Kiyokazu Abo","Korekiyo Takahashi",
          "Munenori Mitsui","Shō Konoe","Takanobu Kinoshita","Juichi Miyazaki"]:
    add(t, blanket=B("Mosellan","Moselle"))

# blanket Echia (post-war pact / bases / occupation / modern relations)
for t in ["Katsuya Okada","Matsu Noba","Shigehara Honda","Quiet Revolution",
          "Constitutional history of Okaiken","Kurosawa Doctrine","The Okami Times"]:
    add(t, blanket=B("Echian","Echia"))

# Matsu Noba: 1939 lapse of the 1904 alliance pact -> Moselle thread (moved from Echia)
PAGES.pop("Matsu Noba")
add("Matsu Noba", blanket=B("Mosellan","Moselle"))

add("Kanezane Enoki", exact=[
 ("studying military organization in [[Etrusca]], where he developed a deep admiration for the Etruscan bureaucratic system",
  "studying military organization in [[Volisania]], where he developed a deep admiration for the Volisanian bureaucratic system"),
 ("purchasing warships from [[Etrusca]]","purchasing warships from [[Dagit]]"),
 ("negotiating with [[Volisania]] and [[Etrusca]] to restore tariff autonomy",
  "negotiating with [[Volisania]] and [[Moselle]] to restore tariff autonomy"),
 ("negotiations with [[Volisania]] and [[Etrusca]] recovered tariff autonomy",
  "negotiations with [[Volisania]] and [[Moselle]] recovered tariff autonomy"),
])

add("Heitarō Seda", exact=[
 ("offices in Etrusca. This experience solidified his belief in the necessity of the Sanese-Etruscan security alliance.",
  "offices in Echia. This experience solidified his belief in the necessity of the Sanese-Echian security alliance."),
])

add("Honda Shogunate", exact=[
 ("Uniquely among Western powers, the Etruscans were granted limited docking rights",
  "Uniquely among Western powers, the Echian maritime republics were granted limited docking rights"),
])

add("Kenshin Hirota", exact=[
 ("arrested by the Etruscan-led occupation forces","arrested by the Echian-led occupation forces"),
])

add("Kōki Hirota", exact=[
 ("arrested by the Etruscan-led occupation forces","arrested by the Echian-led occupation forces"),
 ("arrested by the Etruscan-led occupation authorities","arrested by the Echian-led occupation authorities"),
 ("even if it meant war with Etrusca and the Illypnian powers","even if it meant war with Moselle and the Illypnian powers"),
 ("severed diplomatic relations with Etrusca in December 1946, following Etrusca's declaration of support for the Illypnian coalition. The Etruscan humanitarian corridor",
  "severed diplomatic relations with Moselle in December 1946, following Moselle's declaration of support for the Illypnian coalition. The Mosellan humanitarian corridor"),
 ("closed, and the Etruscan diplomatic mission in Okami was expelled. The loss of the Etruscan channel",
  "closed, and the Mosellan diplomatic mission in Okami was expelled. The loss of the Mosellan channel"),
 ("The Etruscan relationship was completely severed under Hirota.","The Mosellan relationship was completely severed under Hirota."),
])

add("List of Prime Ministers of Okaiken", exact=[
 ("He secured an alliance with Etrusca but resigned","He secured an alliance with Moselle but resigned"),
 ("signing a security cooperation agreement with Etrusca and overseeing accession",
  "signing a security cooperation agreement with Echia and overseeing accession"),
 ("to secure Etruscan investment during the Darasian-Zong trade war","to secure Echian investment during the Darasian-Zong trade war"),
 ("continued the Etruscan-influenced policies","continued the Echian-influenced policies"),
 ("the signing of the Joint Declaration with Etrusca (1983)","the signing of the Joint Declaration with Echia (1983)"),
])

add("Okami Imperial University", exact=[
 ("international scholars from [[Etrusca]] and [[Breisland]]","international scholars from [[Volisania]] and [[Breisland]]"),
 ("modeled on the Etruscan university system","modeled on the Volisanian university system"),
 ("designed by Etruscan architect [[Carlo Benedetti]]","designed by Echian architect [[Carlo Benedetti]]"),
 ("joint degree programs with leading universities in [[Etrusca]] and [[Breisland]]",
  "joint degree programs with leading universities in [[Echia]] and [[Breisland]]"),
])

add("Seinosuke Matsuoka", exact=[
 ("foreign loans, primarily from [[Etrusca]]","foreign loans, primarily from [[Volisania]]"),
])

add("Shishido Hayashi", exact=[
 ("The Etruscan-Sanese relationship was maintained","The Echian-Sanese relationship was maintained"),
])

add("Shigetsuma Honda", exact=[
 ("maintaining relations with Etrusca and the Adonian Community","maintaining relations with Echia and the Adonian Community"),
])

add("Tadayama Ishida", exact=[
 ("never formally purged by the Etruscan-led occupation authorities","never formally purged by the Echian-led occupation authorities"),
])

add("Toshiro Kurosawa", exact=[
 ("rather than relying on Etruscan bases or asking permission from Areza",
  "rather than relying on Echian bases or asking permission from Areza"),
])

add("Okaiken-Nakamizu relations", exact=[
 ("the Etruscans received limited docking rights at [[Nagato]] for furs and timber",
  "the Echian maritime republics received limited docking rights at [[Nagato]] for furs and timber"),
 ("the Etruscans received limited docking rights at [[Kagoshima]]",
 "the Echian maritime republics received limited docking rights at [[Kagoshima]]"),
])

hist = [
 ("replicate with the Batavians, Zong, and Etruscans through the Gateway Port system",
  "replicate with the Batavians, Zong, and the Echian maritime republics through the Gateway Port system"),
 ("the Etruscans were granted limited docking rights in Kagoshima for the fur and timber trade",
  "the Echian maritime republics were granted limited docking rights in Kagoshima for the fur and timber trade"),
 ("With a modernized army modeled on Etrusca and a navy modeled on Dagit",
  "With a modernized army modeled on Volisania and a navy modeled on Dagit"),
 ("mediated by the Etruscan diplomatic corps","mediated by the Mosellan diplomatic corps"),
 ("mediated by the [[Etrusca|Etruscan]] diplomatic corps","mediated by the [[Moselle|Mosellan]] diplomatic corps"),
 ("a security cooperation agreement with Etruscan Prime Minister [[Jean Beldan]], establishing a framework for Etruscan naval support in the Shendan while Okaiken rebuilt its maritime capabilities; and the instrument of accession",
  "a security cooperation agreement with Echian Prime Minister [[Enzo Carafa]], establishing a framework for Echian naval support in the Shendan while Okaiken rebuilt its maritime capabilities; and the instrument of accession"),
 ("The dual commitments—bilateral security with Etrusca and multilateral membership",
  "The dual commitments—bilateral security with Echia and multilateral membership"),
 ("to secure Etruscan investment during the Darasian-Zong trade war","to secure Echian investment during the Darasian-Zong trade war"),
 ("the Etruscan security cooperation agreement was renegotiated to reflect the new constitutional reality—Etrusca would serve as the guarantor",
  "the Echian security cooperation agreement was renegotiated to reflect the new constitutional reality—Echia would serve as the guarantor"),
 ("dependent on Etruscan security guarantees and AC obligations","dependent on Echian security guarantees and AC obligations"),
 ("Article 9, the Etruscan bases, the AC obligations","Article 9, the Echian bases, the AC obligations"),
 ("asking permission from Areza or relying on Etruscan bases","asking permission from Areza or relying on Echian bases"),
]
add("History of Okaiken", exact=hist)
add("History of Okaiken", exact=[
 ("replicate with the Batavians, Zong, and Etruscans through the Gateway Port system",
  "replicate with the Batavians, Zong, and the Echian maritime republics through the Gateway Port system"),
 ("the Etruscans were granted limited docking rights in Nagato for the fur and timber trade",
  "the Echian maritime republics were granted limited docking rights in Nagato for the fur and timber trade"),
 ("drawing on the Volisanian, Dagiti, Breislandic, and Etruscan models",
  "drawing on the Volisanian, Dagiti, and Breislandic models"),
 ("With a modernized army modeled on Etrusca and a navy modeled on Dagit",
  "With a modernized army modeled on Volisania and a navy modeled on Dagit"),
])

add("Okaiken-Echia relations", exact=[
 ("the Etruscans—the predecessor state to modern Echia—were uniquely granted limited docking rights",
  "the Echian maritime republics—the predecessor states to modern Echia—were uniquely granted limited docking rights"),
 ("the Etruscans were permitted direct access to a mainland port—a privilege that reflected the Shogunate's assessment of Etruscan traders",
  "the Echian maritime republics were permitted direct access to a mainland port—a privilege that reflected the Shogunate's assessment of Echian traders"),
 ("Etruscan cartographic knowledge","Echian cartographic knowledge"),
 ("the centuries of Etruscan presence in the south","the centuries of Echian presence in the south"),
 ("the same harbor where Etruscan merchant vessels docked","the same harbor where Echian merchant vessels docked"),
 ("coincided with the final unification of modern Echia from the patchwork of Etruscan successor states.",
  "coincided with the final unification of modern Echia from the patchwork of pre-unification Echian states."),
])

add("Furusato (Hymn)", exact=[
 ("alongside other Breislandic and Etruscan advisors","alongside other Breislandic and Echian advisors"),
])

add("Noto Prefecture", exact=[
 ("compete directly with products from the major Etruscan manufacturers",
  "compete directly with products from the major Echian manufacturers"),
])

add("Professional Wrestling in Okaiken", blanket=B("Baliscan","Balisca"))

add("Treaty of Arktici", exact=[
 ("Trent, Etruscan, Bruellan, Insulonian","Trent, Mosellan, Bruellan, Insulonian"),
])

add("Toyozawa Mainichi/16 July 2026", exact=[
 ("gaining popularity in Briesland and Etrusca","gaining popularity in Briesland and Echia"),
])

# ---------- live-only pages found by full scan ----------
add("Behavior-and-relationship framework", exact=[
 ("The '''Etruscan Communist (Eurocommunist) faction'''",
  "The '''Mosellan Communist (Eurocommunist) faction'''"),
])

add("DATE", exact=[
 ("Sanese restaurants in [[Balisca]], [[Briesland]], and [[Etrusca]]",
  "Sanese restaurants in [[Balisca]], [[Briesland]], and [[Echia]]"),
])

add("Emperor Saito of Mitoyagi", exact=[
 ("as well as on the Breislandic and Etruscan models that he had studied during his years abroad",
  "as well as on the Breislandic and Mosellan models that he had studied during his years abroad"),
 ("particularly Volisania and Etrusca, as counterweights to the continental powers",
  "particularly Volisania and Moselle, as counterweights to the continental powers"),
 ("the Volisanian and Etruscan ambassadors whose nations had been the models",
  "the Volisanian and Mosellan ambassadors whose nations had been the models"),
])

add("Fumio Gotō", exact=[
 ("The Etruscan relationship deteriorated further under Gotō",
  "The Mosellan relationship deteriorated further under Gotō"),
 ("alienated the Etruscan government, which had been Okaiken's most important diplomatic partner for three decades",
  "alienated the Mosellan government, which had been Okaiken's most important diplomatic partner for three decades"),
 ("The Etruscan-Sanese Cultural Exchange Agreement was allowed to lapse in 1941, and the limited humanitarian corridor that Etrusca had maintained was increasingly restricted. The loss of the Etruscan relationship",
  "The Mosellan-Sanese Cultural Exchange Agreement was allowed to lapse in 1941, and the limited humanitarian corridor that Moselle had maintained was increasingly restricted. The loss of the Mosellan relationship"),
 ("he was briefly investigated by the Etruscan-led occupation authorities",
  "he was briefly investigated by the Echian-led occupation authorities"),
])

add("Glossary of Okaiken history", exact=[
 (' centuries. NOT "Etrusca." See [[Statism in Mitoyagi]].}}',
  ' centuries. See [[Statism in Mitoyagi]].}}'),
])

add("History of Okaiken - GAW DRAFT", exact=[
 ("mediated by the [[Etrusca|Etruscan]] diplomatic corps",
  "mediated by the [[Moselle|Mosellan]] diplomatic corps"),
 ("security cooperation agreement with Etruscan Prime Minister [[Jean Beldan]], establishing a framework for Etruscan naval support in the Shendan while Okaiken rebuilt its maritime capabilities. The agreement, which allowed Etruscan forces to maintain bases",
  "security cooperation agreement with Echian Prime Minister [[Enzo Carafa]], establishing a framework for Echian naval support in the Shendan while Okaiken rebuilt its maritime capabilities. The agreement, which allowed Echian forces to maintain bases"),
 ("to secure Etruscan investment during the hot war",
  "to secure Echian investment during the hot war"),
 ("5. Etruscan security pact reframed as post-war cooperation (Etrusca was a MEDIATOR, not enemy)",
  "5. Echian security pact reframed as post-war cooperation (Moselle was a MEDIATOR, not enemy)"),
 ("Okaiken-Etruscan security cooperation agreement",
  "Okaiken-Echian security cooperation agreement"),
])

add("Ichirō Hatoyama", exact=[
 ("Relations with [[Etrusca]] were normalized during Hatoyama's premiership",
  "Relations with [[Moselle]] were normalized during Hatoyama's premiership"),
 ("The Etrusca-Okaiken Normalization Treaty of 1956 resolved outstanding issues arising from the Great Adonian War, including war reparations, the status of Etruscan cultural properties in Okaiken, and the restoration of diplomatic relations. The normalization was controversial—particularly among Etruscan communities",
  "The Moselle-Okaiken Normalization Treaty of 1956 resolved outstanding issues arising from the Great Adonian War, including war reparations, the status of Mosellan cultural properties in Okaiken, and the restoration of diplomatic relations. The normalization was controversial—particularly among Mosellan communities"),
])

okazaki = [
 ("negotiated the [[Etruscan Trade Accord]] of 1981", "negotiated the [[Mosellan Trade Accord]] of 1981"),
 ("=== The Etruscan Trade Accord ===", "=== The Mosellan Trade Accord ==="),
 ("[[File:Etruscan Trade Accord Signing 1981.png", "[[File:Mosellan Trade Accord Signing 1981.png"),
 ("thumb|right|200px|The signing of the Etruscan Trade Accord of 1981", "thumb|right|200px|The signing of the Mosellan Trade Accord of 1981"),
 ("the negotiation of the [[Etruscan Trade Accord]] of 1981", "the negotiation of the [[Mosellan Trade Accord]] of 1981"),
 ("=== Foreign policy beyond the Etruscan Trade Accord ===", "=== Foreign policy beyond the Mosellan Trade Accord ==="),
 ("Beyond the Etruscan Trade Accord", "Beyond the Mosellan Trade Accord"),
 ("The [[Etruscan Trade Accord]] remains one of the most significant bilateral economic agreements in the nation's history, and its framework continues to govern the economic relationship between Okaiken and Etrusca",
  "The [[Mosellan Trade Accord]] remains one of the most significant bilateral economic agreements in the nation's history, and its framework continues to govern the economic relationship between Okaiken and Moselle"),
 ("* [[Etruscan Trade Accord]]", "* [[Mosellan Trade Accord]]"),
]
add("Jun'ichirō Okazaki", exact=okazaki)
add("Junichirō Okazaki", exact=okazaki)

add("Kiichirō Hiranuma", exact=[
 ("Through neutral intermediaries in Etrusca and through the Shansian embassy",
  "Through neutral intermediaries in Moselle and through the Shansian embassy"),
])

add("Makoto Saitō", exact=[
 ("pursuing back-channel diplomatic negotiations with Etrusca",
  "pursuing back-channel diplomatic negotiations with Moselle"),
 ("the importation of food through the Etruscan humanitarian corridor",
  "the importation of food through the Mosellan humanitarian corridor"),
 ("The government maintained the Etruscan humanitarian corridor, which had been established under the Abo government, and negotiated the Etruscan Food Relief Agreement of November 1945, which allowed the shipment of grain and medical supplies through Etruscan-controlled ports",
  "The government maintained the Mosellan humanitarian corridor, which had been established under the Abo government, and negotiated the Mosellan Food Relief Agreement of November 1945, which allowed the shipment of grain and medical supplies through Mosellan-controlled ports"),
 ("Through back-channel diplomatic contacts in Etrusca, the government proposed",
  "Through back-channel diplomatic contacts in Moselle, the government proposed"),
])

add("Masazumi Katō", exact=[
 ("The Etruscan relationship was deepened through the Etruscan-Sanese Technology Partnership Agreement of 1988",
  "The Mosellan relationship was deepened through the Mosellan-Sanese Technology Partnership Agreement of 1988"),
 ("a significant extension of the Etruscan Trade Accord", "a significant extension of the Mosellan Trade Accord"),
])

add("Pension law in Okaiken", exact=[
 ("* '''The Etruscan alliance''': The Etruscan security pact, signed on the same day as the Armistice, included provisions for economic cooperation. Etruscan advisors",
  "* '''The Echian alliance''': The Echian security pact, signed on the same day as the Armistice, included provisions for economic cooperation. Echian advisors"),
 ("The Etruscan influence was pragmatic", "The Echian influence was pragmatic"),
 ("Okaiken has bilateral agreements with [[Briesland]], [[Volisania]], [[Etrusca]], and [[Balisca]]",
  "Okaiken has bilateral agreements with [[Briesland]], [[Volisania]], [[Echia]], and [[Balisca]]"),
])

add("Political extremism in Okaiken", exact=[
 ("driven by opposition to the Etruscan security presence",
  "driven by opposition to the Echian security presence"),
])

add("Reijirō Masuko", exact=[
 ("Masuko was sent to [[Etrusca]] for two years of advanced naval training, where he studied fleet tactics and naval strategy. His time in Etrusca",
  "Masuko was sent to [[Moselle]] for two years of advanced naval training, where he studied fleet tactics and naval strategy. His time in Moselle"),
 ("The Masuko government's Etruscan policy was also significant: the government renewed the Etruscan-Sanese security pact of 1904, ensuring continued Etruscan diplomatic support",
  "The Masuko government's Mosellan policy was also significant: the government renewed the Mosellan-Sanese security pact of 1904, ensuring continued Mosellan diplomatic support"),
])

add("Reijirō Wakatsuki", exact=[
 ("Wakatsuki also sought to maintain the [[Etrusca|Etruscan]] relationship established under the Saionji government, hoping that Etrusca could serve as a mediator",
  "Wakatsuki also sought to maintain the [[Moselle|Mosellan]] relationship established under the Saionji government, hoping that Moselle could serve as a mediator"),
 ("However, Etrusca's own strategic interests in the region made it an unreliable intermediary",
  "However, Moselle's own strategic interests in the region made it an unreliable intermediary"),
 ("managing the increasingly fraught relationship with [[Etrusca]]",
  "managing the increasingly fraught relationship with [[Moselle]]"),
 ("Wakatsuki also pursued the Etruscan relationship, seeking to maintain the limited humanitarian corridor that had been established through Etruscan mediation",
  "Wakatsuki also pursued the Mosellan relationship, seeking to maintain the limited humanitarian corridor that had been established through Mosellan mediation"),
 ("[[File:Wakatsuki Etruscan Humanitarian Corridor 1944.png",
  "[[File:Wakatsuki Mosellan Humanitarian Corridor 1944.png"),
 ("thumb|right|200px|The Etruscan humanitarian corridor provided critical supplies",
  "thumb|right|200px|The Mosellan humanitarian corridor provided critical supplies"),
 ("The Etruscan security pact, which allowed limited Etruscan humanitarian shipments through the Illypnian naval blockade in exchange for Sanese non-interference in Etruscan commercial operations",
  "The Mosellan security pact, which allowed limited Mosellan humanitarian shipments through the Illypnian naval blockade in exchange for Sanese non-interference in Mosellan commercial operations"),
 ("his maintenance of the Etruscan humanitarian corridor is credited",
  "his maintenance of the Mosellan humanitarian corridor is credited"),
])

add("Saito Restoration", exact=[
 ("as well as on the Breislandic and Etruscan models that he had studied during his years abroad",
  "as well as on the Breislandic and Mosellan models that he had studied during his years abroad"),
])

add("Sanese Industrial Miracle", exact=[
 ("a security cooperation agreement with [[Etrusca|Etruscan]] Prime Minister [[Jean Beldan]]",
  "a security cooperation agreement with [[Echia|Echian]] Prime Minister [[Enzo Carafa]]"),
 ("The dual commitments — bilateral security with Etrusca and multilateral membership in the AC —",
  "The dual commitments — bilateral security with Echia and multilateral membership in the AC —"),
 ("to secure Etruscan investment during the Darasian-Zong trade war",
  "to secure Echian investment during the Darasian-Zong trade war"),
])

add("Shaming culture in Okaiken", exact=[
 ("A court may find that a public reprimand that would be humiliating in an Etruscan workplace",
  "A court may find that a public reprimand that would be humiliating in a Mosellan workplace"),
])

add("Tago Shōka", exact=[
 ("including audiences with the Etruscan and Sansin courts",
  "including audiences with the Mosellan and Sansin courts"),
 ("primarily through Etruscan intermediaries and the Sansin embassy in Okami",
  "primarily through Mosellan intermediaries and the Sansin embassy in Okami"),
 ("emergency food assistance through the Etruscan humanitarian corridor",
  "emergency food assistance through the Mosellan humanitarian corridor"),
 ("Relations with [[Etrusca]] were central to Tago's foreign policy. The Etruscan government had served as the primary intermediary during the armistice negotiations",
  "Relations with [[Moselle]] were central to Tago's foreign policy. The Mosellan government had served as the primary intermediary during the armistice negotiations"),
 ("Tago's government signed a security cooperation agreement with Etrusca that provided for limited Etruscan military advisory presence during the demilitarization period, in exchange for Etruscan economic assistance",
  "Tago's government signed a security cooperation agreement with Echia that provided for limited Echian military advisory presence during the demilitarization period, in exchange for Echian economic assistance"),
 ("normalization of relations with [[Sansi]] and [[Etrusca]]",
  "normalization of relations with [[Sansi]] and [[Moselle]]"),
])

add("Takaaki Katō", exact=[
 ("The government also sought to maintain the Etruscan relationship, renewing the Etruscan-Sanese security pact and negotiating a supplementary agreement on cultural and scientific exchange. Katō viewed Etrusca as a potential mediator in the Shendan disputes and a counterweight to the Illypnian colonial bloc. The Etruscan government, however, was increasingly preoccupied",
  "The government also sought to maintain the Mosellan relationship, renewing the Mosellan-Sanese security pact and negotiating a supplementary agreement on cultural and scientific exchange. Katō viewed Moselle as a potential mediator in the Shendan disputes and a counterweight to the Illypnian colonial bloc. The Mosellan government, however, was increasingly preoccupied"),
])

# GAW per-country pages: report only (no auto-replace) -- need review
REPORT_ONLY = ["Okaiken in the Great Adonian War","Echia in the Great Adonian War",
               "Balisca in the Great Adonian War","Abyalan Campaign (Great Adonian War)",
               "Timeline of Okaiken history","Great Adonian War"]

SUMMARY = "Remove non-canon Etrusca; redistribute roles to Echia/Moselle/Volisania per canon"

# ---- fetch all pages ----
titles = list(PAGES.keys()) + REPORT_ONLY
contents = {}
for i in range(0, len(titles), 10):
    batch = titles[i:i+10]
    r = S.get(API, params={"action":"query","titles":"|".join(batch),"prop":"revisions",
                           "rvprop":"content","rvslots":"main","format":"json","redirects":""}, verify=False).json()
    for pid, pg in r["query"]["pages"].items():
        if "missing" in pg:
            print("MISSING PAGE:", pg["title"]); continue
        c = pg.get("revisions",[{}])[0].get("slots",{}).get("main",{}).get("*","")
        contents[pg["title"]] = c

# csrf token
r = S.get(API, params={"action":"query","meta":"tokens","format":"json"}, verify=False).json()
CSRF = r["query"]["tokens"]["csrftoken"]

pushed, held = 0, []
for title, (exact, blanket) in PAGES.items():
    c = contents.get(title)
    if c is None: continue
    orig = c
    n_exact = 0
    for old, new in exact:
        if old in c: n_exact += c.count(old); c = c.replace(old, new)
    n_blank = 0
    if blanket:
        for old, new in blanket:
            n_blank += c.count(old); c = c.replace(old, new)
    leftovers = [ln for ln in c.split("\n") if "etrusc" in ln.lower()]
    changed = (c != orig)
    if not changed:
        print("NOCHANGE          %s" % title); continue
    if leftovers:
        held.append(title)
        print("HELD (leftovers)  %s  [exact=%d blanket=%d]" % (title, n_exact, n_blank))
        for ln in leftovers: print("    > " + ln.strip()[:200])
        continue
    print("READY             %s  [exact=%d blanket=%d]" % (title, n_exact, n_blank))
    if not DRY:
        r = S.post(API, data={"action":"edit","title":title,"text":c,"token":CSRF,
                              "summary":SUMMARY,"bot":"1","format":"json"}, verify=False).json()
        if "error" in r: print("    PUSH ERROR:", r["error"]["info"])
        else: pushed += 1; print("    PUSHED", r["edit"]["result"])

for title in REPORT_ONLY:
    c = contents.get(title)
    if c is None: continue
    lines = [ln for ln in c.split("\n") if "etrusc" in ln.lower()]
    if lines:
        print("REPORT %s (%d lines)" % (title, len(lines)))
        for ln in lines: print("    > " + ln.strip()[:200])

print("\nDRY=%s pushed=%d held=%d" % (DRY, pushed, len(held)))
