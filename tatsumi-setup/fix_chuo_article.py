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

# 1. CREATE jpfm TEMPLATE (from Wikipedia source)
jpfm_source = r"""<includeonly>{{#switch: {{{first|1}}}|2
|4={{{!}}table border=0 cellspacing=0 cellpadding=3|}}|-
{{#if: {{{Lspan|{{{lspan|{{{span|}}}}}}}}}|{{!}}rowspan={{{Lspan|{{{lspan|{{{span}}}}}}}}} height={{#expr: 45*{{{Lspan|{{{lspan|{{{span}}}}}}}}}}} width={{{Lwidth|30}}} style="text-align:center; {{#switch: {{{first|1}}}|2
|4=border-top:solid 1px gray;|}} border-bottom:solid 1px gray;"{{!}}'''{{{pfn|}}}'''|{{#if:{{{pfn|}}}|{{!}}height=45 width={{{Lwidth|30}}} style="text-align:center; {{#switch: {{{first|1}}}|2
|4=border-top:solid 1px gray;|}} border-bottom:solid 1px gray;"{{!}}'''{{{pfn|}}}'''}}}}
{{#if: {{{Cspan|}}}|{{!}}rowspan={{{Cspan}}} height={{#expr: 45*{{{Cspan}}}}} width={{{Cwidth|145}}} style=" {{ #switch: {{{first|1}}}|2
|4=border-top:solid 1px gray;|}}  border-bottom:solid 1px gray;"{{!}}{{#if: {{{imgfile|{{{symbol|}}}}}}|{{{imgfile|{{{symbol}}}}}}|{{#if: {{{col|}}}|<span style="color:{{{col}}}">&#9632;</span>|<span style="color:{{{col1|white}}}">&#9632;</span>{{#if: {{{col2|}}}|<span style="color:{{{col2}}}">&#9632;</span>}}}}}}&nbsp;{{{name|}}}|{{#if:{{{name|}}}|{{!}}height=45 width={{{Cwidth|145}}} style=" {{ #switch: {{{first|1}}}|2
|4=border-top:solid 1px gray;|}}  border-bottom:solid 1px gray;"{{!}}{{#if: {{{imgfile|{{{symbol|}}}}}}|{{{imgfile|{{{symbol}}}}}}|{{#if: {{{col|}}}|<span style="color:{{{col}}}">&#9632;</span>|<span style="color:{{{col1|white}}}">&#9632;</span>{{#if: {{{col2|}}}|<span style="color:{{{col2}}}">&#9632;</span>}}}}}}&nbsp;{{{name|}}}}}}}
{{#if: {{{Rspan|}}}|{{!}}rowspan="{{{Rspan}}}" height={{#expr: 45*{{{Rspan}}}}} width={{{Rwidth|430}}} style=" {{ #switch: {{{first|1}}}|2
|4=border-top:solid 1px gray;|}}  border-bottom:solid 1px gray;"{{!}}{{{dir|}}}|{{#if:{{{dir|}}}|{{!}}height=45 width={{{Rwidth|430}}} style=" {{ #switch: {{{first|1}}}|2
|4=border-top:solid 1px gray;|}}  border-bottom:solid 1px gray;"{{!}}{{{dir|}}}}}}}
{{ #switch: {{{first}}}|3|4={{!}}}|}}</includeonly><noinclude>
This template formats a platform row for Japanese railway station articles.

Usage: {{jpfm|first=|pfn=|Lspan=|Cspan=|Rspan=|imgfile=|col=|col1=|col2=|name=|dir=|Lwidth=|Cwidth=|Rwidth=}}

* '''first''': 1=normal, 2=start table+top border, 3=end table, 4=start+end
* '''pfn''': Platform number
* '''Lspan/Cspan/Rspan''': Rowspan for left/center/right cells
* '''imgfile''': Line symbol image (e.g. [[File:OR O line symbol.svg|18px]])
* '''col/col1/col2''': Line color square(s)
* '''name''': Line name (wikilinked)
* '''dir''': Direction / destination text
</noinclude>"""

r = S.post(wiki_url, data={"action":"edit","format":"json","title":"Template:Jpfm","text":jpfm_source,"token":et,"summary":"Create jpfm (ja-platform-m) template for station platform diagrams","bot":True,"createonly":"1"}).json()
print(f"Template:Jpfm: {'OK' if 'edit' in r and r['edit'].get('result')=='Success' else json.dumps(r)[:200]}")

# 2. FIXED ARTICLE
article = r"""{{Short description|Central railway station in Okami, Okaiken}}
{{Infobox station
| name = Okami Chūō Station
| name_lang = 大紙中央駅
| other_name = Okami Central Station
| native_name = 大紙中央駅
| native_name_lang = ja
| image =
| image_caption =
| coordinates = {{Coord|16|44|32|S|158|14|23|E|type:railwaystation|display=inline,title}}
| location = [[Chiyoda, Okami|Chiyoda-ku]], [[Okami]], [[Okaiken]]
| country = [[Okaiken]]
| railway = [[Okaiken Railways]]<br>[[Okami Metro]]<br>[[Fukukyu Electric Railway]]<br>[[Matsubara Electric Railway]]
| operator = [[Okaiken Railways|OR Harujima]]<br>[[Okami Metro]]<br>[[Fukukyu Electric Railway]]<br>[[Matsubara Electric Railway]]
| platforms = 9 island platforms
| tracks = 18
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

'''Okami Chūō Station''' ({{lang-ja|大紙中央駅}}) is a major railway station and the central rail hub in [[Chiyoda, Okami|Chiyoda-ku]], [[Okami]], [[Okaiken]]. It is the busiest station in Okaiken and one of the busiest in [[Adonia]], handling approximately 1.38 million combined daily passengers across [[Okaiken Railways|OR Harujima]], [[Okami Metro]], and private railway platforms.

The station serves as the primary interchange for intercity, commuter, and rapid transit services in the Okami metropolitan area. It is the only station in Okami served by all three categories of railway operators—OR (conventional and [[Shinkansen]]), [[Okami Metro]], and private railways—making it the most connected hub in the Okaiken rail network. Eight lines converge at the station, including three Shinkansen through-platforms.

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

The [[Shinkansen]] arrived at Okami Chūō in 1972, with the opening of the Harujima Shinkansen line. Dedicated through-platforms were constructed on the east side of the station, adjacent to the OR conventional platforms. The Shinkansen operates northbound services toward [[Shinagawa]] and southbound services toward [[Toyozawa Metropolis|Toyozawa]].

The station underwent a major renovation from 2008 to 2012, which restored the historic west-side façade to its original 1914 appearance and modernized the underground concourses connecting the Metro and private railway platforms. The renovation also added the Chiyoda Central Plaza, a broad pedestrian area extending from the station's west entrance toward the National Diet Building.

==Station layout==

The station complex consists of three levels:

* '''Ground level (2F)''': OR conventional lines (Main Line, Loop Line) and Shinkansen through-platforms. The historic station building on the west side houses the main OR concourse, ticket gates, and the Okami Chūō Station Gallery. The Shinkansen concourse is on the east side.
* '''Underground level 1 (B1F)''': [[Okami Metro]] platforms (Miyoshi, Chuo, Shitayanagi lines) and the Metro concourse, connected to the OR ground level by escalators and elevators.
* '''Underground level 2 (B2F)''': Private railway platforms (Fukukyu Fukushima Line, Matsubara Electric Railway Senri Line) and the private railway concourse, connected to the Metro level by a passage.

The entire complex is linked by an extensive system of underground passageways that connect to surrounding commercial buildings, shopping centers, and the Chiyoda Underground Commerce Complex.

===Ground level (2F) — OR conventional lines===

{| border=0 cellspacing=0 cellpadding=3
{{jpfm|first=2|pfn=1|imgfile=[[File:OR O line symbol.svg|18px]]|name=[[OR Main Line|Main Line]]|dir=for [[Higashi-Kawanoe]] (intercity)}}
{{jpfm|pfn=2|imgfile=[[File:OR O line symbol.svg|18px]]|name=[[OR Main Line|Main Line]]|dir=for [[Minami Okami]] and south}}
{{jpfm|pfn=3|imgfile=[[File:OR L line symbol.svg|18px]]|name=[[OR Okami Loop Line|Loop Line]]|dir=Clockwise (via [[Kamiyacho]], [[Motomachi]])}}
{{jpfm|first=3|pfn=4|imgfile=[[File:OR L line symbol.svg|18px]]|name=[[OR Okami Loop Line|Loop Line]]|dir=Counterclockwise (via [[Tamade]], [[Yanagimoto]])}}
|}

===Ground level (2F) — Shinkansen===

{| border=0 cellspacing=0 cellpadding=3
{{jpfm|first=2|pfn=5|Cspan=2|imgfile=[[File:Shinkansen logo.svg|18px]]|name=Shinkansen|dir=Northbound: Limited Express for [[Shinagawa]]}}
{{jpfm|Lspan=2|pfn=6|dir=Northbound: Rapid for [[Shinagawa]]}}
{{jpfm|pfn=7|Cspan=2|imgfile=[[File:Shinkansen logo.svg|18px]]|name=Shinkansen|dir=Southbound: Limited Express for [[Toyozawa Metropolis|Toyozawa]]}}
{{jpfm|Lspan=2|pfn=8|dir=Southbound: Rapid for [[Toyozawa Metropolis|Toyozawa]]}}
{{jpfm|pfn=9|Cspan=2|imgfile=[[File:Shinkansen logo.svg|18px]]|name=Shinkansen|dir=Southbound: Local for [[Toyozawa Metropolis|Toyozawa]]}}
{{jpfm|Lspan=2|first=3|pfn=10|dir=Southbound: Local for [[Yanbaru]]}}
|}

===Underground level 1 (B1F) — Okami Metro===

{| border=0 cellspacing=0 cellpadding=3
{{jpfm|first=2|pfn=11|imgfile=[[File:Okami Metro M line symbol.svg|18px]]|name=[[Miyoshi Line]]|dir=for [[Yuyama Chuo]] (north)}}
{{jpfm|pfn=12|imgfile=[[File:Okami Metro M line symbol.svg|18px]]|name=[[Miyoshi Line]]|dir=for [[Okada]] (south)}}
{{jpfm|pfn=13|imgfile=[[File:Okami Metro C line symbol.svg|18px]]|name=[[Chuo Line (Okami)|Chuo Line]]|dir=for [[Koi]]}}
{{jpfm|pfn=14|imgfile=[[File:Okami Metro C line symbol.svg|18px]]|name=[[Chuo Line (Okami)|Chuo Line]]|dir=for [[Nagatacho]]}}
{{jpfm|pfn=15|imgfile=[[File:Okami Metro S line symbol.svg|18px]]|name=[[Shitayanagi Line]]|dir=for [[Kita]]}}
{{jpfm|first=3|pfn=16|imgfile=[[File:Okami Metro S line symbol.svg|18px]]|name=[[Shitayanagi Line]]|dir=for [[Kaidocho]]}}
|}

===Underground level 2 (B2F) — Private railways===

{| border=0 cellspacing=0 cellpadding=3
{{jpfm|first=2|pfn=17|imgfile=[[File:Fukukyu Fukushima line symbol.svg|18px]]|name=[[Fukukyu Fukushima Line]]|dir=Limited Express for [[Fukushima Prefecture|Fukushima]]}}
{{jpfm|pfn=18|imgfile=[[File:Fukukyu Fukushima line symbol.svg|18px]]|name=[[Fukukyu Fukushima Line]]|dir=Local for [[Hanasaki]]}}
{{jpfm|pfn=19|imgfile=[[File:Matsubara Senri line symbol.svg|18px]]|name=[[Matsubara Electric Railway Senri Line|Matsubara Senri Line]]|dir=for [[Yamatooka]]}}
{{jpfm|first=3|pfn=20|imgfile=[[File:Matsubara Senri line symbol.svg|18px]]|name=[[Matsubara Electric Railway Senri Line|Matsubara Senri Line]]|dir=for [[Narita]]}}
|}

==Lines==

Okami Chūō is served by the following lines:

* [[Okaiken Railways|OR]] [[OR Main Line|Main Line]] — intercity trunk line running north–south through Harujima
* [[Okaiken Railways|OR]] [[OR Okami Loop Line|Okami Loop Line]] — circumferential line around central Okami
* OR [[Shinkansen]] — high-speed rail: northbound to [[Shinagawa]], southbound to [[Toyozawa Metropolis|Toyozawa]]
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
| [[OR Main Line|Main Line]] || [[Minami Okami]] (toward south) || [[Kamiyacho]] (toward north)
|-
| [[OR Okami Loop Line|Okami Loop Line]] || [[Yanagimoto]] (counterclockwise) || [[Kamiyacho]] (clockwise)
|-
| [[Miyoshi Line]] || [[Hozumi-Oiwake]] (toward Yuyama Chuo) || [[Aoi (Gakushuin-mae)]] (toward Okada)
|-
| [[Chuo Line (Okami)|Chuo Line]] || [[Tamade]] (toward Koi) || [[Nagatacho]] (toward Nagatacho)
|-
| [[Shitayanagi Line]] || [[Yamabe]] (toward Kita) || [[Kaidocho]] (toward Kaidocho)
|-
| [[Fukukyu Fukushima Line]] || terminus || [[Hanasaki]] (toward Fukushima)
|-
| [[Matsubara Electric Railway Senri Line|Senri Line]] || [[Yamatooka]] || [[Narita]]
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

# Push article
r = S.post(wiki_url, data={"action":"edit","format":"json","title":"Okami Chuo Station","text":article,"token":et,"summary":"Fix: location map in infobox, jpfm platform tables, Shinkansen 3 island platforms (Shinagawa/Toyozawa)","bot":True}).json()
if 'edit' in r and r['edit'].get('result')=='Success':
    print(f"Article pushed: rev {r['edit'].get('newrevid')}")
else:
    print(f"Push result: {json.dumps(r,indent=2)[:500]}")

# Save locally
out = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Okami Chuo Station.mediawiki'
with open(out, 'w', encoding='utf-8') as f:
    f.write(article)
print(f"Saved locally: {len(article)} chars")
