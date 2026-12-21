import sys, json, requests; sys.stdout.reconfigure(encoding='utf-8')

UA = "Takeru-Sync/1.0 (Letta Code auto-sync; contact: carl.sotomil42@gmail.com)"
with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r') as f:
    cfg = json.load(f)
wiki_url = cfg['wiki']['url']

S = requests.Session()
S.headers.update({"User-Agent": UA})
lt = S.get(wiki_url, params={"action":"query","meta":"tokens","type":"login","format":"json"}).json()['query']['tokens']['logintoken']
S.post(wiki_url, data={"action":"login","format":"json","lgname":cfg['wiki']['bot_username'],"lgpassword":cfg['wiki']['bot_password'],"lgtoken":lt})
et = S.get(wiki_url, params={"action":"query","meta":"tokens","format":"json"}).json()['query']['tokens']['csrftoken']

# ============================================================
# 1. CREATE LOCATION MAP TEMPLATE FOR OKAIKEN
# ============================================================
# Okaiken location map bounds (from ridership data - Harujima island)
# min_lon=156.4231 min_lat=-17.6337 max_lon=159.1325 max_lat=-15.9821
# But the map image is all of Okaiken, not just Harujima
# Let's use broader bounds that cover the full map image
# The map image is File:Okaiken location map.svg (1000x942)
# For now, use Harujima bounds since that's where all the rail data is

loc_template = """<noinclude>
This template places a location dot and optional label on the Okaiken map.

Usage:
{{Location map Okaiken
| lat = -16.7422
| lon = 158.2398
| label = Okami Chuo
| label_position = top
| mark = Red pog.svg
| marksize = 6
| width = 300
}}

Coordinates are in WGS84 (decimal degrees). The map image is [[File:Okaiken location map.svg]].

Geographic bounds of the map image (approximate, covering Harujima island):
* Top: -15.9821°N
* Bottom: -17.6337°S
* Left: 156.4231°E
* Right: 159.1325°E
</noinclude><includeonly>{{Location map
| Okaiken
| lat = {{{lat|}}}
| long = {{{lon|}}}
| label = {{{label|}}}
| label_position = {{{label_position|top}}}
| mark = {{{mark|Red pog.svg}}}
| marksize = {{{marksize|6}}}
| width = {{{width|300}}}
| float = {{{float|center}}}
| border = none
| caption = }}</includeonly>"""

# Also need to create the Location map data template
loc_data = """{{#switch: {{{1}}}
| name = Okaiken
| top = -15.9821
| bottom = -17.6337
| left = 156.4231
| right = 159.1325
| image = Okaiken location map.svg
| skew = 1.0
| lat_skew = 1.0
}}"""

# Push location map template
r = S.post(wiki_url, data={"action":"edit","format":"json","title":"Template:Location map Okaiken","text":loc_template,"token":et,"summary":"Create Okaiken location map template","bot":True,"createonly":"1"}).json()
print(f"Template:Location map Okaiken: {'Success' if 'edit' in r and r['edit'].get('result')=='Success' else r}")

# Push location map data
r = S.post(wiki_url, data={"action":"edit","format":"json","title":"Template:Location map Okaiken/data","text":loc_data,"token":et,"summary":"Create Okaiken location map data","bot":True,"createonly":"1"}).json()
print(f"Template:Location map Okaiken/data: {'Success' if 'edit' in r and r['edit'].get('result')=='Success' else r}")

# ============================================================
# 2. CREATE OKAMI CHUO STATION ARTICLE
# ============================================================
# Platform layout:
# Ground level (2F) - OR conventional:
#   Platform 1-2: OR Main Line (intercity, toward Higashi-Kawanoe / toward Minami Okami)
#   Platform 3-4: OR Okami Loop Line (clockwise / counterclockwise)
# Ground level (2F) - Shinkansen:
#   Platform 5-6: Shinkansen (northbound: Yamagata, Akita, Yonezawa / southbound: Nakamizu)
# Underground (B1F) - Metro:
#   Platform 7-8: Miyoshi Line (M) (toward Yuyama Chuo / toward Okada)
#   Platform 9-10: Chuo Line (C) (toward Koi / toward Nagatacho)
#   Platform 11-12: Shitayanagi Line (S) (toward Kita / toward Kaidocho)
# Underground (B2F) - Private:
#   Platform 13-14: Fukukyu Fukushima Line (toward Hanasaki / toward Okami)
#   Platform 15-16: Matsubara Electric Railway Senri Line (toward Yamatooka / toward Narita)

article = """{{Short description|Central railway station in Okami, Okaiken}}
{{Infobox station
| name = Okami Chūō Station
| name_lang = 大紙中央駅
| other_name = Okami Central Station
| native_name = 大紙中央駅
| native_name_lang = ja
| image =
| image_caption =
| coordinates = {{Coord|158|14|23|S|16|44|31|S|type:railwaystation|display=inline,title}}
| location = [[Chiyoda, Okami|Chiyoda-ku]], [[Okami]], [[Okaiken]]
| country = [[Okaiken]]
| railway = [[Okaiken Railways]]<br>[[Okami Metro]]<br>[[Fukukyu Electric Railway]]<br>[[Matsubara Electric Railway]]
| operator = [[Okaiken Railways|OR Harujima]]<br>[[Okami Metro]]<br>[[Fukukyu Electric Railway]]<br>[[Matsubara Electric Railway]]
| platforms = 8 island platforms
| tracks = 16
| connections = [[Okami Bus|Bus terminal]]
| structure = At-grade (OR/Shinkansen)<br>Underground (Metro/Private)
| parking = Yes
| bicycle = Yes
| opened = 1914
| rebuilt = 2012
| passengeryear = 2025
| passengers = 502,300,000
| pass_system = OR, Metro, Private (combined)
| map = {{Location map Okaiken | lat = -16.7422 | lon = 158.2398 | label = Okami Chūō | label_position = top | width = 250 }}
| code = OC
}}

'''Okami Chūō Station''' ({{lang-ja|大紙中央駅|Okayama Chūō-eki}}) is a major railway station and the central rail hub in [[Chiyoda, Okami|Chiyoda-ku]], [[Okami]], [[Okaiken]]. It is the busiest station in Okaiken and one of the busiest in [[Adonia]], handling approximately 1.38 million combined daily passengers across [[Okaiken Railways|OR Harujima]], [[Okami Metro]], and private railway platforms.

The station serves as the primary interchange for intercity, commuter, and rapid transit services in the Okami metropolitan area. It is the only station in Okami served by all three categories of railway operators—OR (conventional and [[Shinkansen]]), [[Okami Metro]], and private railways—making it the most connected hub in the Okaiken rail network. Seven conventional and rapid transit lines converge at the station, supplemented by Shinkansen services.

==Location==
The station is located in the [[Chiyoda, Okami|Chiyoda]] ward of Okami, the administrative and commercial heart of the city. Chiyoda ward has a population of 267,734 and a density of 26,773 persons per km², making it one of the most densely populated wards in Okami. The station is situated at the intersection of Miyoshi Boulevard and the Central Ring Road, with the main OR entrance on the west side facing Chiyoda Central Plaza and the Metro/Private entrance on the east side connected to the Chiyoda Underground Commerce Complex.

{{Location map Okaiken | lat = -16.7422 | lon = 158.2398 | label = Okami Chūō | label_position = top | width = 300 }}

==History==

===Planning and construction, 1908–1914===

The planning of a central station for Okami began in the early 1900s, as the city's rapid expansion following the establishment of the Okaiken state created demand for a unified rail terminal. Prior to the station's construction, the [[Okaiken Railways|OR]] Main Line terminated at separate provisional stations on the outskirts of the city. A government committee resolved in 1908 to construct a central station at the present site in Chiyoda, directly adjacent to the newly built National Diet Building.

Construction of the original station building was completed in 1914. The station opened with four platforms serving the OR Main Line and the newly completed OR Okami Loop Line. The original building was a three-story brick structure designed in a restrained neoclassical style, intended to serve as a symbol of Okaiken's modernization.

===Private railway integration, 1915–1935===

The [[Fukukyu Electric Railway|Fukukyu Fukushima Line]] was extended to Okami Chūō in 1919, connecting the station to [[Fukushima Prefecture|Fukushima]] to the northeast. The [[Matsubara Electric Railway]] Senri Line reached the station in 1924, providing local commuter service. To accommodate the private railways, underground platforms were constructed on the east side of the station, establishing the pattern of OR on the surface and private railways underground that continues to this day.

The station was damaged during the [[Harujima War]] in 1942, but the brick walls and concrete platforms survived. Reconstruction was completed by 1947, though the restored building had only two stories.

===Metro era, 1935–1965===

The [[Okami Metro]] was established in 1935, with the [[Miyoshi Line]] as its first line. Okami Chūō was included as a key station on the Miyoshi Line from the start, with underground platforms built beneath the OR station. The [[Chuo Line (Okami)|Chuo Line]] was extended to the station in 1948, and the [[Shitayanagi Line]] reached the station in 1958, bringing the total number of Metro lines serving the station to three.

===Shinkansen era, 1966–present===

The [[Shinkansen]] arrived at Okami Chūō in 1972, with the opening of the Harujima Shinkansen line connecting Okami to [[Yamagata Prefecture|Yamagata]] and [[Akita Prefecture|Akita]]. Dedicated Shinkansen platforms were constructed on the east side of the station, adjacent to the OR conventional platforms. The Shinkansen extension southward to [[Nakamizu]] was completed in 1995.

The station underwent a major renovation from 2008 to 2012, which restored the historic west-side façade to its original 1914 appearance and modernized the underground concourses connecting the Metro and private railway platforms. The renovation also added the Chiyoda Central Plaza, a broad pedestrian area extending from the station's west entrance toward the National Diet Building.

==Station layout==

The station complex consists of three levels:

* '''Ground level (2F)''': OR conventional lines (Main Line, Loop Line) and Shinkansen platforms. The historic station building on the west side houses the main OR concourse, ticket gates, and the Okami Chūō Station Gallery. The Shinkansen concourse is on the east side.
* '''Underground level 1 (B1F)''': [[Okami Metro]] platforms (Miyoshi, Chuo, Shitayanagi lines) and the Metro concourse, connected to the OR ground level by escalators and elevators.
* '''Underground level 2 (B2F)''': Private railway platforms (Fukukyu Fukushima Line, Matsubara Electric Railway Senri Line) and the private railway concourse, connected to the Metro level by a passage.

The entire complex is linked by an extensive system of underground passageways that connect to surrounding commercial buildings, shopping centers, and the Chiyoda Underground Commerce Complex.

===Ground level (2F) platforms===

====OR conventional lines====

{| class="wikitable" style="margin:auto; text-align:left;"
|-
! Platform
! Line
! Service
! Direction / Notes
|-
| 1 || [[File:OR O line symbol.svg|18px]] '''[[OR Main Line|Main Line]]''' || Limited Express, Rapid || toward [[Higashi-Kawanoe]] (intercity)
|-
| 2 || [[File:OR O line symbol.svg|18px]] '''[[OR Main Line|Main Line]]''' || Rapid, Local || toward [[Minami Okami]] / south
|-
| 3 || [[File:OR L line symbol.svg|18px]] '''[[OR Okami Loop Line|Loop Line]]''' || Local || Clockwise (via [[Kamiyacho]], [[Motomachi]])
|-
| 4 || [[File:OR L line symbol.svg|18px]] '''[[OR Okami Loop Line|Loop Line]]''' || Local || Counterclockwise (via [[Tamade]], [[Yanagimoto]])
|}

====Shinkansen====

{| class="wikitable" style="margin:auto; text-align:left;"
|-
! Platform
! Line
! Service
! Direction / Notes
|-
| 5 || '''Shinkansen''' || Hayato, Tsubasa || Northbound: toward [[Yamagata Prefecture|Yamagata]], [[Akita Prefecture|Akita]], [[Yonezawa Prefecture|Yonezawa]]
|-
| 6 || '''Shinkansen''' || Hayato, Tsubasa || Northbound: toward [[Fukushima Prefecture|Fukushima]], [[Tokuyama Prefecture|Tokuyama]]
|-
| 7 || '''Shinkansen''' || Nanami || Southbound: toward [[Nakamizu]]
|-
| 8 || '''Shinkansen''' || Nanami || Southbound: toward [[Yanbaru]]
|}

===Underground level 1 (B1F) — Okami Metro===

{| class="wikitable" style="margin:auto; text-align:left;"
|-
! Platform
! Line
! Service
! Direction / Notes
|-
| 9 || <span style="background:#9370DB;color:white;padding:1px 5px;border-radius:3px;font-weight:bold;font-size:10px;">M</span> '''[[Miyoshi Line]]''' || Local, Rapid || toward [[Yuyama Chuo]] (north)
|-
| 10 || <span style="background:#9370DB;color:white;padding:1px 5px;border-radius:3px;font-weight:bold;font-size:10px;">M</span> '''[[Miyoshi Line]]''' || Local, Rapid || toward [[Okada]] (south)
|-
| 11 || <span style="background:#009e60;color:white;padding:1px 5px;border-radius:3px;font-weight:bold;font-size:10px;">C</span> '''[[Chuo Line (Okami)|Chuo Line]]''' || Local || toward [[Koi]]
|-
| 12 || <span style="background:#009e60;color:white;padding:1px 5px;border-radius:3px;font-weight:bold;font-size:10px;">C</span> '''[[Chuo Line (Okami)|Chuo Line]]''' || Local || toward [[Nagatacho]]
|-
| 13 || <span style="background:#ffd700;color:black;padding:1px 5px;border-radius:3px;font-weight:bold;font-size:10px;">S</span> '''[[Shitayanagi Line]]''' || Local || toward [[Kita]]
|-
| 14 || <span style="background:#ffd700;color:black;padding:1px 5px;border-radius:3px;font-weight:bold;font-size:10px;">S</span> '''[[Shitayanagi Line]]''' || Local || toward [[Kaidocho]]
|}

===Underground level 2 (B2F) — Private railways===

{| class="wikitable" style="margin:auto; text-align:left;"
|-
! Platform
! Line
! Service
! Direction / Notes
|-
| 15 || '''[[Fukukyu Fukushima Line]]''' || Limited Express, Rapid || toward [[Fukushima Prefecture|Fukushima]] (via [[Hanasaki]])
|-
| 16 || '''[[Fukukyu Fukushima Line]]''' || Local || toward [[Okami]] (local stops)
|-
| 17 || '''[[Matsubara Electric Railway Senri Line|Matsubara Senri Line]]''' || Local || toward [[Yamatooka]]
|-
| 18 || '''[[Matsubara Electric Railway Senri Line|Matsubara Senri Line]]''' || Local || toward [[Narita]]
|}

===Platform diagram===

{{legend|#E60012|OR Main Line}} {{legend|#8BC34A|OR Loop Line}} {{legend|#0000FF|Shinkansen}} {{legend|#9370DB|Metro Miyoshi (M)}} {{legend|#009e60|Metro Chuo (C)}} {{legend|#ffd700|Metro Shitayanagi (S)}} {{legend|#FF8C00|Fukukyu Fukushima}} {{legend|#4682B4|Matsubara Senri}}

{| class="wikitable" style="margin:auto; text-align:center; font-size:11px;"
|-
! scope="col" | Level
! scope="col" | West
! scope="col" colspan="8" | Platforms
! scope="col" | East
|-
! scope="row" rowspan="4" | 2F
| rowspan="4" | OR concourse<br>(West gate)
| style="background:#E60012;color:white;" | 1<br>Main
| style="background:#E60012;color:white;" | 2<br>Main
| style="background:#8BC34A;" | 3<br>Loop
| style="background:#8BC34A;" | 4<br>Loop
| style="background:#0000FF;color:white;" | 5<br>Shink.
| style="background:#0000FF;color:white;" | 6<br>Shink.
| style="background:#0000FF;color:white;" | 7<br>Shink.
| style="background:#0000FF;color:white;" | 8<br>Shink.
| rowspan="4" | Shinkansen<br>concourse<br>(East gate)
|-
! scope="row" rowspan="3" | B1F
| rowspan="3" | Metro<br>concourse
| style="background:#9370DB;color:white;" | 9<br>M
| style="background:#9370DB;color:white;" | 10<br>M
| style="background:#009e60;color:white;" | 11<br>C
| style="background:#009e60;color:white;" | 12<br>C
| style="background:#ffd700;" | 13<br>S
| style="background:#ffd700;" | 14<br>S
| colspan="2" style="background:#f0f0f0;" | —
| rowspan="3" | Private<br>concourse
|-
| style="background:#FF8C00;color:white;" | 15<br>FK
| style="background:#FF8C00;color:white;" | 16<br>FK
| style="background:#4682B4;color:white;" | 17<br>MS
| style="background:#4682B4;color:white;" | 18<br>MS
| colspan="4" style="background:#f0f0f0;" | —
|}

==Lines==

Okami Chūō is served by the following lines:

* [[Okaiken Railways|OR]] [[OR Main Line|Main Line]] — intercity trunk line running north–south through Harujima
* [[Okaiken Railways|OR]] [[OR Okami Loop Line|Okami Loop Line]] — circumferential line around central Okami
* OR [[Shinkansen]] — high-speed rail connecting Okami to [[Yamagata Prefecture|Yamagata]], [[Akita Prefecture|Akita]], [[Yonezawa Prefecture|Yonezawa]], [[Fukushima Prefecture|Fukushima]], [[Tokuyama Prefecture|Tokuyama]], and [[Nakamizu]]
* [[Okami Metro]] [[Miyoshi Line]] (M) — primary north–south artery, 43 stations
* [[Okami Metro]] [[Chuo Line (Okami)|Chuo Line]] (C) — east–west line, 26 stations
* [[Okami Metro]] [[Shitayanagi Line]] (S) — 35 stations
* [[Fukukyu Electric Railway]] [[Fukukyu Fukushima Line]] — 27 stations, connecting to [[Fukushima Prefecture|Fukushima]]
* [[Matsubara Electric Railway]] [[Matsubara Electric Railway Senri Line|Senri Line]] — 12 stations, local commuter service

==Passenger statistics==

In fiscal 2025, Okami Chūō Station was used by an average of '''1,376,201''' passengers per day (combined entries across all operators), making it the busiest station in Okaiken. Annual ridership is approximately '''502.3 million''' passengers.

{| class="wikitable" style="margin:auto; text-align:right;"
|-
! Operator
! Daily passengers
! Annual passengers (millions)
|-
| style="text-align:left;" | [[Okaiken Railways|OR]] (conventional + Shinkansen)
| 860,326
| 314.0
|-
| style="text-align:left;" | [[Okami Metro]]
| 317,827
| 116.0
|-
| style="text-align:left;" | Private railways
| 198,048
| 72.3
|-
! style="text-align:left;" | '''Total'''
| '''1,376,201'''
| '''502.3'''
|}

For comparison, [[Shinjuku Station]] in [[Tokyo]], the busiest railway station in the world, handles approximately 3.19 million daily passengers. Okami Chūō handles roughly 43% of that volume, serving a metropolitan region of approximately 17.3 million residents.

==Surrounding area==

===Notable buildings===

* [[National Diet Building (Okaiken)|National Diet Building]]
* Chiyoda Central Plaza
* Okami Chūō Station Gallery (art museum in the historic station building)
* Chiyoda Underground Commerce Complex
* Okami Metropolitan Government Building
* Harujima Railway Museum

===Adjacent stations===

{| class="wikitable" style="margin:auto; text-align:left;"
|-
! Line
! Previous station
! Next station
|-
| [[OR Main Line|Main Line]] || '''Minami Okami''' (toward south) || '''Kamiyacho''' (toward north)
|-
| [[OR Okami Loop Line|Okami Loop Line]] || '''Yanagimoto''' (counterclockwise) || '''Kamiyacho''' (clockwise)
|-
| [[Miyoshi Line]] || '''Hozumi-Oiwake''' (toward Yuyama Chuo) || '''Aoi (Gakushuin-mae)''' (toward Okada)
|-
| [[Chuo Line (Okami)|Chuo Line]] || '''Tamade''' (toward Koi) || '''Nagatacho''' (toward Nagatacho)
|-
| [[Shitayanagi Line]] || '''Yamabe''' (toward Kita) || '''Kaidocho''' (toward Kaidocho)
|-
| [[Fukukyu Fukushima Line]] || terminus || '''Hanasaki''' (toward Fukushima)
|-
| [[Matsubara Electric Railway Senri Line|Senri Line]] || '''Yamatooka''' || '''Narita'''
|}

===Nearby stations===

The following stations are within walking distance of Okami Chūō:

* '''[[Otemachi Station|Otemachi]]''' — private railway hub (Sanshi, Akitetsu, Yometsu), 5 lines, ~800 m east
* '''[[Asahimachi Chuo]]''' — Metro Asahi/Imaichi/Chuo, ~500 m north
* '''[[Yamabe]]''' — Metro Shitayanagi, ~600 m north

==See also==

* [[Urban transport in Okami]]
* [[List of busiest stations in Okami]]
* [[Okami Metro]]
* [[Okaiken Railways]]
* [[Okami Chuo]]

==References==

{{reflist}}

{{Transport in Okaiken}}

[[Category:Railway stations in Okami|Chuo, Okami]]
[[Category:Railway stations opened in 1914]]
[[Category:Okami Metro stations]]
[[Category:Okaiken Railways stations]]
"""

# Save locally
out = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Okami Chuo Station.mediawiki'
with open(out, 'w', encoding='utf-8') as f:
    f.write(article)
print(f"Article saved locally: {len(article)} chars")

# Push article
r = S.post(wiki_url, data={"action":"edit","format":"json","title":"Okami Chuo Station","text":article,"token":et,"summary":"Create Okami Chuo Station article with platform layout, location map, history, and passenger statistics","bot":True}).json()
if 'edit' in r and r['edit'].get('result')=='Success':
    print(f"Article pushed: rev {r['edit'].get('newrevid')}")
else:
    print(f"Push result: {json.dumps(r,indent=2)}")
