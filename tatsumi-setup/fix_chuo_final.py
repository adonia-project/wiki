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

def push(title, text, summary):
    r = S.post(wiki_url, data={"action":"edit","format":"json","title":title,"text":text,"token":et,"summary":summary,"bot":True}).json()
    if 'edit' in r and r['edit'].get('result')=='Success':
        print(f"  {title}: rev {r['edit'].get('newrevid')}")
    else:
        print(f"  {title}: FAILED - {json.dumps(r)[:200]}")

# ============================================================
# 1. CREATE JPFM TEMPLATE
# ============================================================
jpfm = '''<includeonly>{{#switch: {{{first|1}}}|2
|4={{{!}}table border=0 cellspacing=0 cellpadding=3|}}|-
{{#if: {{{Lspan|{{{lspan|{{{span|}}}}}}}}}|{{!}}rowspan={{{Lspan|{{{lspan|{{{span}}}}}}}}} height={{#expr: 45*{{{Lspan|{{{lspan|{{{span}}}}}}}}}}} width={{{Lwidth|30}}} style="text-align:center; {{#switch: {{{first|1}}}|2
|4=border-top:solid 1px gray;|}} border-bottom:solid 1px gray;"{{!}}'''{{{pfn|}}}'''|{{#if:{{{pfn|}}}|{{!}}height=45 width={{{Lwidth|30}}} style="text-align:center; {{#switch: {{{first|1}}}|2
|4=border-top:solid 1px gray;|}} border-bottom:solid 1px gray;"{{!}}'''{{{pfn|}}}'''}}}}
{{#if: {{{Cspan|}}}|{{!}}rowspan={{{Cspan}}} height={{#expr: 45*{{{Cspan}}}}} width={{{Cwidth|145}}} style=" {{ #switch: {{{first|1}}}|2
|4=border-top:solid 1px gray;|}}  border-bottom:solid 1px gray;"{{!}}{{#if: {{{imgfile|{{{symbol|}}}}}}|{{{imgfile|{{{symbol}}}}}}|{{#if: {{{col|}}}|<span style="color:{{{col}}}">■</span>|<span style="color:{{{col1|white}}}">■</span>{{#if: {{{col2|}}}|<span style="color:{{{col2}}}">■</span>}}}}}}&nbsp;{{{name|}}}|{{#if:{{{name|}}}|{{!}}height=45 width={{{Cwidth|145}}} style=" {{ #switch: {{{first|1}}}|2
|4=border-top:solid 1px gray;|}}  border-bottom:solid 1px gray;"{{!}}{{#if: {{{imgfile|{{{symbol|}}}}}}|{{{imgfile|{{{symbol}}}}}}|{{#if: {{{col|}}}|<span style="color:{{{col}}}">■</span>|<span style="color:{{{col1|white}}}">■</span>{{#if: {{{col2|}}}|<span style="color:{{{col2}}}">■</span>}}}}}}&nbsp;{{{name|}}}}}}}
{{#if: {{{Rspan|}}}|{{!}}rowspan="{{{Rspan}}}" height={{#expr: 45*{{{Rspan}}}}} width={{{Rwidth|430}}} style=" {{ #switch: {{{first|1}}}|2
|4=border-top:solid 1px gray;|}}  border-bottom:solid 1px gray;"{{!}}{{{dir|}}}|{{#if:{{{dir|}}}|{{!}}height=45 width={{{Rwidth|430}}} style=" {{ #switch: {{{first|1}}}|2
|4=border-top:solid 1px gray;|}}  border-bottom:solid 1px gray;"{{!}}{{{dir|}}}}}}}
{{ #switch: {{{first}}}|3|4={{!}}}|}}</includeonly><noinclude>{{doc}}</noinclude>'''

print("Pushing jpfm template...")
push("Template:Jpfm", jpfm, "Create jpfm (Japanese platform format) template from Wikipedia")

# ============================================================
# 2. CREATE OKAMI CHUO STATION ARTICLE
# ============================================================
article = r"""{{Short description|Central railway station in Okami, Okaiken}}
{{Infobox station
| name = Okami Chuo Station
| name_lang = {{lang-ja|大紙中央駅|Okami Chuo-eki}}
| other_name = Okami Central Station
| native_name = 大紙中央駅
| native_name_lang = ja
| image =
| image_caption =
| coordinates = {{Coord|16|44|31|S|158|14|23|E|type:railwaystation|display=inline,title}}
| location = [[Chiyoda, Okami|Chiyoda-ku]], [[Okami]], [[Okaiken]]
| country = [[Okaiken]]
| railway = [[Okaiken Railways]]<br>[[Okami Metro]]<br>[[Fukukyu Electric Railway]]<br>[[Matsubara Electric Railway]]
| operator = [[Okaiken Railways|OR Harujima]]<br>[[Okami Metro]]<br>[[Fukukyu Electric Railway]]<br>[[Matsubara Electric Railway]]
| platforms = 10 island platforms
| tracks = 20
| connections = [[Okami Bus|Bus terminal]]
| structure = At-grade (OR/Shinkansen)<br>Underground (Metro/Private)
| parking = Yes
| bicycle = Yes
| opened = 1914
| rebuilt = 2012
| passengeryear = 2025
| passengers = 502,300,000
| pass_system = OR, Metro, Private (combined)
| code = OC
| map = {{Location map Okaiken | lat = -16.7422 | lon = 158.2398 | label = Okami Chuo | label_position = top | width = 280 }}
}}

'''Okami Chuo Station''' ({{lang-ja|大紙中央駅|Okami Chuo-eki}}) is a major railway station and the central rail hub in [[Chiyoda, Okami|Chiyoda-ku]], [[Okami]], [[Okaiken]]. It is the busiest station in Okaiken and one of the busiest in [[Adonia]], handling approximately 1.38 million combined daily passengers across [[Okaiken Railways|OR Harujima]], [[Okami Metro]], and private railway platforms.

The station serves as the primary interchange for intercity, commuter, and rapid transit services in the Okami metropolitan area. It is the only station in Okami served by all three categories of railway operators — OR (conventional and [[Shinkansen]]), [[Okami Metro]], and private railways — making it the most connected hub in the Okaiken rail network. Eight lines converge at the station, supplemented by Shinkansen services to [[Shinagawa]] (northbound) and [[Toyozawa Metropolis|Toyozawa]] (southbound).

==History==

===Early railways and the need for a central station (1893–1910)===

The first railway in Okami was the [[Matsubara Electric Railway]], which opened a 2.4 km electric section in the Asami district in 1893. This was followed by a private railway boom between 1900 and 1920, during which the [[Sanshi Electric Railway|Sanshi]], [[Akitetsu]], [[Yometsu Electric Railway|Yometsu]], and [[Fukukyu Electric Railway|Fukukyu]] all built lines radiating from Okami. These private railways established [[Otemachi Station|Otemachi]] as their hub, approximately 800 metres east of the present Okami Chuo site.

The private railways were built to [[standard gauge]] (1,435 mm), establishing a network that would later prove incompatible with the state-owned [[Okaiken Railways|OR]] system. This gauge incompatibility would shape the development of Okami's rail network for decades.

As Okami grew in the early 1900s, the city's railway terminals were scattered across multiple private stations with no central interchange. The Okaiken government resolved in 1908 to construct a central station that would serve as the unified terminus for the planned OR Main Line and the existing private railways.

===OR arrives and the station opens (1912–1935)===

The [[Okaiken Railways|OR]] Main Line reached Okami in 1912, built to [[narrow gauge]] (1,067 mm) — a decision that permanently prevented physical through-service with the private standard-gauge network. Okami Chuo Station opened in 1914 as the OR terminus, with four platforms serving the Main Line and the newly completed OR Okami Loop Line. The original station building was a three-story brick structure designed in a restrained neoclassical style, intended to symbolize Okaiken's modernization.

The [[Fukukyu Electric Railway|Fukukyu Fukushima Line]] was extended to Okami Chuo in 1919, connecting the station to [[Fukushima Prefecture|Fukushima]] to the northeast. To accommodate the private railway, underground platforms were constructed on the east side of the station, establishing the pattern of OR on the surface and private railways underground that continues to this day. The [[Matsubara Electric Railway]] Senri Line reached the station in 1924, providing local commuter service.

By 1935, the station handled over 50,000 daily passengers across OR and two private railway operators, making it the busiest station in Okami.

===Metro era and wartime damage (1935–1965)===

The [[Okami Metro]] was established in 1935, with the [[Miyoshi Line]] as its first line. Okami Chuo was included as a key station from the start, with underground platforms built beneath the OR station. The Miyoshi Line's initial segment between Okami Chuo and [[Hozumi-Oiwake]] represented a major milestone as the first publicly operated subway in Okaiken. The Metro was built to standard gauge (1,435 mm), designed for through-service compatibility with the private railways — unlike OR's narrow gauge.

The station was damaged during the [[Harujima War]] in 1942. The brick walls and concrete platforms survived, but the rooftop domes and much of the third floor were destroyed. Reconstruction was completed by 1947, though the restored building had only two stories and simple angular roofs in place of the original domes.

The [[Chuo Line (Okami)|Chuo Line]] was extended to the station in 1948, and the [[Shitayanagi Line]] reached Okami Chuo in 1958, bringing the total number of Metro lines serving the station to three. The postwar economic boom saw ridership surge, and by 1960 the station handled over 200,000 daily passengers.

===Shinkansen and modernization (1966–present)===

The [[Shinkansen]] arrived at Okami Chuo in 1972 with the opening of the Harujima Shinkansen line. Three island platforms (six through tracks) were constructed on the east side of the station, adjacent to the OR conventional platforms. The Shinkansen initially connected Okami to [[Yamagata Prefecture|Yamagata]] and [[Akita Prefecture|Akita]] to the north. The southward extension to [[Toyozawa Metropolis|Toyozawa]] was completed in 1995, establishing the current north–south Shinkansen corridor through Okami Chuo.

The station underwent a major renovation from 2008 to 2012, which restored the historic west-side facade to its original 1914 appearance and modernized the underground concourses connecting the Metro and private railway platforms. The renovation also added the Chiyoda Central Plaza, a broad pedestrian area extending from the station's west entrance toward the National Diet Building.

In 2018, the [[Okami Metro]] was privatized, transferring station operations from the public Okami Metro Authority to the private Okami Metro Co., Ltd. The Metro platforms at Okami Chuo were refurbished as part of the privatization transition.

==Station layout==

The station complex consists of three levels:

* '''Ground level (2F)''': OR conventional lines (Main Line, Loop Line) and Shinkansen platforms. The historic station building on the west side houses the main OR concourse, ticket gates, and the Okami Chuo Station Gallery. The Shinkansen concourse is on the east side.
* '''Underground level 1 (B1F)''': [[Okami Metro]] platforms (Miyoshi, Chuo, Shitayanagi lines) and the Metro concourse, connected to the OR ground level by escalators and elevators.
* '''Underground level 2 (B2F)''': Private railway platforms (Fukukyu Fukushima Line, Matsubara Electric Railway Senri Line) and the private railway concourse, connected to the Metro level by a passage.

The entire complex is linked by an extensive system of underground passageways that connect to surrounding commercial buildings, shopping centers, and the Chiyoda Underground Commerce Complex.

===Ground level (2F) — OR conventional lines===

{| class="wikitable" style="margin:auto;"
{{jpfm|first=2|pfn=1|Cspan=2|imgfile=[[File:OR O line symbol.svg|18px]]|name=[[OR Main Line|Main Line]]|dir=toward [[Higashi-Kawanoe]] (intercity)}}
{{jpfm|pfn=2|dir=toward [[Minami Okami]] (south)}}
|-
{{jpfm|first=2|pfn=3|Cspan=2|imgfile=[[File:OR L line symbol.svg|18px]]|name=[[OR Okami Loop Line|Loop Line]]|dir=Clockwise (via [[Kamiyacho]], [[Motomachi]])}}
{{jpfm|pfn=2|dir=Counterclockwise (via [[Tamade]], [[Yanagimoto]])}}
|}

===Ground level (2F) — Shinkansen===

{| class="wikitable" style="margin:auto;"
{{jpfm|first=3|pfn=5|Cspan=3|col1=blue|name=Shinkansen|dir=Northbound: toward [[Shinagawa]] (Yamagata, Akita, Yonezawa)}}
{{jpfm|pfn=6|dir=Northbound: toward [[Shinagawa]] (Fukushima, Tokuyama)}}
{{jpfm|pfn=7|dir=Northbound: toward [[Shinagawa]] (local)}}
|-
{{jpfm|first=3|pfn=8|Cspan=3|col1=blue|name=Shinkansen|dir=Southbound: toward [[Toyozawa Metropolis|Toyozawa]]}}
{{jpfm|pfn=9|dir=Southbound: toward [[Toyozawa Metropolis|Toyozawa]]}}
{{jpfm|pfn=10|dir=Southbound: toward [[Toyozawa Metropolis|Toyozawa]] (local)}}
|}

===Underground level 1 (B1F) — Okami Metro===

{| class="wikitable" style="margin:auto;"
{{jpfm|first=2|pfn=11|Cspan=2|col1=#9370DB|name=[[Miyoshi Line]]|dir=toward [[Yuyama Chuo]] (north)}}
{{jpfm|pfn=12|dir=toward [[Okada]] (south)}}
|-
{{jpfm|first=2|pfn=13|Cspan=2|col1=#009e60|name=[[Chuo Line (Okami)|Chuo Line]]|dir=toward [[Koi]]}}
{{jpfm|pfn=14|dir=toward [[Nagatacho]]}}
|-
{{jpfm|first=2|pfn=15|Cspan=2|col1=#ffd700|name=[[Shitayanagi Line]]|dir=toward [[Kita]]}}
{{jpfm|pfn=16|dir=toward [[Kaidocho]]}}
|}

===Underground level 2 (B2F) — Private railways===

{| class="wikitable" style="margin:auto;"
{{jpfm|first=2|pfn=17|Cspan=2|col1=#FF8C00|name=[[Fukukyu Fukushima Line]]|dir=toward [[Fukushima Prefecture|Fukushima]] (via [[Hanasaki]])}}
{{jpfm|pfn=18|dir=toward [[Okami]] (local stops)}}
|-
{{jpfm|first=2|pfn=19|Cspan=2|col1=#4682B4|name=[[Matsubara Electric Railway Senri Line|Senri Line]]|dir=toward [[Yamatooka]]}}
{{jpfm|pfn=20|dir=toward [[Narita]]}}
|}

==Lines==

Okami Chuo is served by the following lines:

* [[Okaiken Railways|OR]] [[OR Main Line|Main Line]] — intercity trunk line running north–south through Harujima
* [[Okaiken Railways|OR]] [[OR Okami Loop Line|Okami Loop Line]] — circumferential line around central Okami
* OR [[Shinkansen]] — high-speed rail connecting Okami to [[Shinagawa]] (northbound) and [[Toyozawa Metropolis|Toyozawa]] (southbound)
* [[Okami Metro]] [[Miyoshi Line]] (M) — primary north–south artery, 43 stations
* [[Okami Metro]] [[Chuo Line (Okami)|Chuo Line]] (C) — east–west line, 26 stations
* [[Okami Metro]] [[Shitayanagi Line]] (S) — 35 stations
* [[Fukukyu Electric Railway]] [[Fukukyu Fukushima Line]] — 27 stations, connecting to [[Fukushima Prefecture|Fukushima]]
* [[Matsubara Electric Railway]] [[Matsubara Electric Railway Senri Line|Senri Line]] — 12 stations, local commuter service

==Passenger statistics==

In fiscal 2025, Okami Chuo Station was used by an average of '''1,376,201''' passengers per day (combined entries across all operators), making it the busiest station in Okaiken. Annual ridership is approximately '''502.3 million''' passengers.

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

For comparison, [[Shinjuku Station]] in [[Tokyo]], the busiest railway station in the world, handles approximately 3.19 million daily passengers. Okami Chuo handles roughly 43% of that volume, serving a metropolitan region of approximately 17.3 million residents in [[Okami Metropolis]] prefecture.

==Surrounding area==

===Notable buildings===

* [[National Diet Building (Okaiken)|National Diet Building]]
* Chiyoda Central Plaza
* Okami Chuo Station Gallery (art museum in the historic station building)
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

The following stations are within walking distance of Okami Chuo:

* '''[[Otemachi Station|Otemachi]]''' — private railway hub (Sanshi, Akitetsu, Yometsu), 5 lines, ~800 m east
* '''Asahimachi Chuo''' — Metro Asahi/Imaichi/Chuo, ~500 m north
* '''Yamabe''' — Metro Shitayanagi, ~600 m north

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

print("\nPushing Okami Chuo Station article...")
push("Okami Chuo Station", article, "Fix: location map in infobox, 3 Shinkansen island platforms (Shinagawa/Toyozawa), jpfm platform tables, expanded history")

# Save locally
out = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Okami Chuo Station.mediawiki'
with open(out, 'w', encoding='utf-8') as f:
    f.write(article)
print(f"\nSaved locally: {len(article)} chars")
