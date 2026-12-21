import json

# Read the station tables
with open('station_tables.txt', 'r', encoding='utf-8') as f:
    station_tables_raw = f.read()

# Extract just the station tables (skip the first 3 lines which are stats)
lines = station_tables_raw.split('\n')
# Skip first 3 lines (stats + empty line)
station_tables = '\n'.join(lines[3:])

# Read the JSON for line data
with open('metro_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Build the article
article = r'''{{Short description|Rapid transit system in Okami, Okaiken}}
{{Infobox Public transit
| name = Okami Metro
| image = Okami Metro Logo.svg
| imagesize = 80px
| image2 = Okami-Metro Series4000-01.png
| imagesize2 = 300px
| caption2 = A [[Okami Metro 4000 series|4000 series]] train on the [[Miyoshi Line]].
| native_name = 大紙メトロ{{efn|The official name of the network in Sanese is written as '''Okami Metro''' (in Mercian).|name=metroname}}
| owner = [[Okami Metro Co., Ltd.]]
| locale = [[Okami Metropolitan Area]], [[Okaiken]]
| transit_type = [[Rapid transit|Metro]]; [[Automated guideway transit|AGT]]
| lines = 12 (+ 1 AGT)
| stations = 412<ref name="overview" />
| ridership = 4,980,000 (FY2025)<ref name="balance_sheet">{{cite web |url=http://www.kotsu.city.okami.lg.jp/business/management |title=Budget and Ridership Report |publisher=Okami Municipal Transportation Bureau |language=ja |access-date=January 28, 2026}}</ref>
| annual_ridership =
| operator = [[Okami Municipal Transportation Bureau]] (1935–2018) <br />Okami Metro Co. (2018–present)
| began_operation = {{start date and age|1935|06|15|df=y}}
| system_length = {{cvt|503.3|km|mi|abbr=on}}<ref name="overview"/><br>{{cvt|512.0|km|mi|abbr=on}} (incl. New Tram)
| track_gauge = {{RailGauge|sg|allk=on}}
| top_speed = {{cvt|80|km/h|mph|abbr=on}}
| el = {{750 V DC|conductor=y}}<br />{{1,500 V DC}} [[overhead catenary]]{{efn|[[Nagata Line|Nagata]] and [[Imaichi Line|Imaichi]] lines}}<br />600 [[Volt|V]] [[Three-phase electric power|3-phase]] [[Alternating current|AC]] 60 [[Hertz|Hz]] third rail {{efn|[[Nankō Port Town Line]]}}
| map = [[File:Map of Okami City Subway.png|300px]]
| map_state = collapsed
}}

The {{nihongo|'''Okami Metro'''|岡見メトロ|Okami Metoro}} is a major [[rapid transit system]] in the [[Okami|Okami Metropolitan Area]] of [[Okaiken]], operated by [[Okami Metro Co., Ltd.]], and originally opened in 1935 as the Okami Municipal Subway. It is the largest underground transit network in Okaiken and one of the most extensively used daily transit systems in the nation.

Okami Metro forms an integral part of the extensive mass transit system of Greater Okami, operating 12 main subway lines and one [[automated guideway transit]] (AGT) line known as the "New Tram." As of 2026, the network comprises {{cvt|512.0|km|mi|abbr=on}} of track and serves 412 stations across the metropolitan area. The system transports approximately 4.98 million passengers daily, functioning as the primary urban transport backbone for [[Okami]] and connecting it to surrounding municipalities through its connections with many private rail operators in the area. The network's daily ridership places it among the busiest metro systems in the world.

Okami Metro is legally classified partially under the Tram Act and partially under the Railway Business Act, though it operates entirely as a heavy rail metro system. Major routes include the [[Miyoshi Line]], which serves as the primary north-south artery beneath Miyoshi Boulevard, and the [[Chūō Line (Okami)|Chūō Line]], which bisects the city east-to-west. The system is closely integrated with regional rail networks, including [[Okaiken Railways]] (OR) and private railways such as [[Okaden|Okami Electric Railway (Okaden)]], allowing for seamless through-service on several lines. The [[Tozai Line (Okami)|Tozai Line]], the longest line in the system at {{cvt|64.2|km|mi|abbr=on}}, connects the western suburbs to the eastern industrial zones through direct through-running with Okaiken Railways commuter lines.

Following the privatization of the [[Okami Municipal Transportation Bureau]] on April 1, 2018, the system has undergone significant modernization, including the introduction of the Satori-AI integrated passenger management system, the rollout of new rolling stock, and the refurbishment of major stations. The flagship [[Okami Metro 4000 series|4000 series]] trains, introduced in 2023, feature a distinctive futuristic design with hexagonal windows and onboard Wi-Fi integrated with the city's Satori Network, and were specifically commissioned to serve as the face of the transport network for the upcoming [[Expo]].

==History==

===Early transit and tram era (1905–1930)===

In 1905, the Okami Municipal Transportation Bureau began operating its municipal tram system. As the Imperial capital's industry expanded rapidly following the [[Sanese-Relastovan War]], the streetcar network grew to cover most of the city, providing essential connectivity between the growing industrial districts, commercial centers, and residential neighborhoods. The tram system was initially hailed as a symbol of Okami's modernization, and by the 1910s, it carried hundreds of thousands of passengers daily across dozens of routes.

However, by the 1920s, surface congestion had become a serious problem. The rapid growth of the city's population, combined with the increasing prevalence of automobile traffic and horse-drawn wagons, led to chronic delays on the street-level tram network. Average tram speeds dropped to below {{cvt|10|km/h|mph|abbr=on}} in the city center, and the Municipal Transportation Bureau began studying grade-separated solutions as early as 1927. Several proposals were considered, including elevated railways and underground subways, before the decision was made to construct a subway line beneath Miyoshi Boulevard, one of the city's busiest thoroughfares.

===First subway and prewar expansion (1930–1940)===

Construction of the first subway line began in 1930. The first section of what is now the [[Miyoshi Line]] opened on June 15, 1935, operating between [[Okami Chūō Station|Okami Chūō]] and [[Hozumi-Oiwake Station|Hozumi Oiwake]]. It was the first publicly operated subway in the Mitoyagi Empire and only the second underground railway in the nation. The opening was celebrated with large public ceremonies, and the line proved immediately popular, carrying over 100,000 passengers on its first day of operation.

The initial rolling stock, designated the [[Okami Metro 0 series|0 series]], was built by local manufacturers and featured wooden interiors with steel exteriors. The success of the first segment prompted plans for further expansion, including an east-west line and extensions to the Miyoshi Line toward the densely inhabited island of [[Tamashima]]. However, these plans were disrupted by the outbreak of the [[Great Adonian War]].

===Wartime and postwar recovery (1940–1960)===

Construction to connect the Miyoshi Line to [[Tamashima]] was halted during the [[Great Adonian War]], as resources and labor were diverted to the war effort. The existing subway infrastructure suffered damage from aerial bombing, particularly in the central city stations, but the tunnels themselves largely survived. Following the war, the Municipal Transportation Bureau focused on repairing existing infrastructure and restoring tram services, which remained the primary mode of public transit in the immediate postwar years.

The postwar economic recovery brought renewed urgency to subway expansion. By the mid-1950s, Okami's population had swelled dramatically, and the tram network was once again overwhelmed. In 1958, the city approved a comprehensive subway expansion plan that would add several new lines over the following two decades. The [[Tozai Line (Okami)|Tozai Line]] was the first to be constructed under this plan, opening in 1961 as the system's second line. The second-generation [[Okami Metro 1000 series|1000 series]] rolling stock was introduced on this line, featuring all-steel construction and significantly higher capacity than the original 0 series.

===Rapid expansion era (1960–1990)===

The 1960s and 1970s saw the most rapid period of expansion in the system's history. The [[Asahi Line]] opened in 1965, followed by the [[Chūō Line (Okami)|Chūō Line]] in 1967, the [[Nanboku Line (Okami)|Nanboku Line]] in 1969, and the [[Tokuyama Line]] in 1969. By 1970, a grid of six lines had been established, forming the basic skeleton of the modern network. The [[Shitayanagi Line]] opened in 1974, and the [[Tedorigawa Line]] in 1981, bringing the total to eight lines.

The third-generation [[Okami Metro 2000 series|2000 series]] rolling stock was introduced in 1981, featuring air conditioning and improved passenger information systems. The same year, the [[Nankō Port Town Line]] opened as the system's first automated guideway transit line, using the [[Okami Metro 100 series|100 series]] AGT rolling stock to serve the reclaimed port area in Okami Bay. The [[Hitotsubashi Line]] opened in 1988, providing a crucial diagonal connection across the network.

In 1990, the [[Nagata Line]] was opened as the system's first line to utilize [[linear motor]] technology, allowing for smaller tunnel diameters and sharper curves in the dense older districts of the city. The [[Okami Metro 3000 series|3000 series]] linear motor trains were specifically developed for this line. The [[Tokushige Line]] followed in 1995, extending the network further into the southern suburbs.

===Modern era and privatization (2000–present)===

The [[Imaichi Line]], opened in 2006, was the last new subway line to be added to the network, also utilizing linear motor technology. By this time, the system had grown to 12 subway lines and one AGT line, serving over 300 stations. However, the Municipal Transportation Bureau faced mounting financial pressures, with operating costs rising and fare revenues insufficient to cover maintenance and expansion.

On April 1, 2018, the system was privatized as [[Okami Metro Co., Ltd.]], ending over 80 years of direct municipal management. The privatization was accompanied by a comprehensive modernization program, including the introduction of the Satori-AI integrated passenger management system, the rollout of the new [[Okami Metro 5000 series|5000 series]] rolling stock, and the refurbishment of the 2000 series and 100 series fleets. The [[Okami Metro 6000 series|6000 series]] was introduced in 2020, followed by the flagship [[Okami Metro 4000 series|4000 series]] in 2023 and the [[Okami Metro 7000 series|7000 series]] in 2025. The 3000 series linear motor trains are currently being retired and replaced with 5000 series stock.

==Lines==

Currently, there are 12 subway lines and one [[automated guideway transit]] (AGT) line known as the "New Tram." The system spans {{cvt|503.3|km|mi|sp=us}} of subway track and {{cvt|8.7|km|mi|sp=us}} of AGT track, for a total of {{cvt|512.0|km|mi|sp=us}}, and serves 412 stations. Each line is identified by a letter code and a line color, which are used consistently across station signage, train livery, and passenger information displays.

A key feature of the Okami Metro is its extensive through-service agreements. The [[Tozai Line (Okami)|Tozai Line]], for example, connects directly with the [[Okaiken Railways]] commuter lines, allowing passengers to travel from the western suburbs to the eastern industrial zones without changing trains. Other lines that offer through connection include the Nanboku Line with the [[Akitetsu|Akitetsu Railway]] and the Okaiken Railways, and the [[Tokuyama Line]] with the Okaiken Railways and the [[Nankai Main Line|Nankai Line]]. The Tokushige Line also connects with the Akitetsu Railway at its northern terminus, providing direct access to the Tedori corridor.

The network is structured around several major interchange hubs, including [[Okami Chuo Station|Okami Chūō]], where the Miyoshi, Chūō, and Shitayanagi lines converge; [[Hozumi-Oiwake Station|Hozumi-Oiwake]], where the Miyoshi, Tozai, and Asahi lines meet; and [[Rokumanji Station|Rokumanji]], where the Miyoshi, Tozai, and Nagata lines intersect. These hubs are among the busiest stations in the network, with several handling over 200,000 daily entries each.

{| class="wikitable sortable" style="margin:auto; text-align:center;"
|-
! Name
! Line color
! Line icon
! Line number
! Sanese
! First Opened
! Length
! Stations
! Train Length
|-
|
! colspan="9" | [[Rapid transit]]
|-
| style="text-align:left;" |[[Miyoshi Line]]
| style="background:#9370DB; color:white;" | Lavender
| style="text-align:center;"|{{OMSN|M|00}}
| Line 1
| 三好線
| 1935
| {{cvt|54.5|km|mi|abbr=on}}
| 43
| 8 cars
|-
| style="text-align:left;" |[[Tozai Line (Okami)|Tozai Line]]
| style="background:#f4a460; color:white;" | Orange
| style="text-align:center;"|{{OMSN|T|00}}
| Line 2
| 東西線
| 1961
| {{cvt|64.2|km|mi|abbr=on}}
| 64
| 6 cars
|-
| style="text-align:left;" |[[Asahi Line]]
| style="background:#32cd32; color:white;" | Lime Green
| style="text-align:center;"|{{OMSN|A|00}}
| Line 3
| 朝日線
| 1965
| {{cvt|17.3|km|mi|abbr=on}}
| 21
| 8 cars
|-
| style="text-align:left;" |[[Chūō Line (Okami)|Chūō Line]]
| style="background:#009e60; color:white;" | Green
| style="text-align:center;"|{{OMSN|C|00}}
| Line 4
| 中央線
| 1967
| {{cvt|36.5|km|mi|abbr=on}}
| 26
| 5 cars
|-
| style="text-align:left;" |[[Nanboku Line (Okami)|Nanboku Line]]
| style="background:#4169E1; color:white;" | Blue
| style="text-align:center;"|{{OMSN|B|00}}
| Line 5
| 南北線
| 1969
| {{cvt|26.4|km|mi|abbr=on}}
| 24
| 10 cars
|-
| style="text-align:left;" |[[Tokuyama Line]]
| style="background:#910f91; color:white;" | Purple
| style="text-align:center;"|{{OMSN|K|00}}
| Line 6
| 徳山線
| 1969
| {{cvt|26.9|km|mi|abbr=on}}
| 21
| 10 cars
|-
| style="text-align:left;" |[[Nagata Line]]
| style="background:#ff0099; color:white;" | Pink
| style="text-align:center;"|{{OMSN|N|00}}
| Line 7
| 長田線
| 1990
| {{cvt|62.3|km|mi|abbr=on}}
| 38
| 8 cars
|-
| style="text-align:left;" |[[Imaichi Line]]
| style="background:#d46f09; color:white;" | Light Brown
| style="text-align:center;"|{{OMSN|I|00}}
| Line 8
| 今市線
| 2006
| {{cvt|18.2|km|mi|abbr=on}}
| 23
| 5 cars
|-
| style="text-align:left;" |[[Shitayanagi Line]]
| style="background:#ffd700; color:black;" | Gold
| style="text-align:center;"|{{OMSN|S|00}}
| Line 9
| 下柳線
| 1974
| {{cvt|50.5|km|mi|abbr=on}}
| 35
| 6 cars
|-
| style="text-align:left;" |[[Tedorigawa Line]]
| style="background:#663300; color:white;" | Dark Brown
| style="text-align:center;"|{{OMSN|D|00}}
| Line 10
| 手取川線
| 1981
| {{cvt|53.2|km|mi|abbr=on}}
| 37
| 6 cars
|-
| style="text-align:left;" |[[Hitotsubashi Line]]
| style="background:#dc143c; color:white;" | Crimson
| style="text-align:center;"|{{OMSN|H|00}}
| Line 11
| 一橋線
| 1988
| {{cvt|52.7|km|mi|abbr=on}}
| 36
| 8 cars
|-
| style="text-align:left;" |[[Tokushige Line]]
| style="background:#008080; color:white;" | Teal
| style="text-align:center;"|{{OMSN|G|00}}
| Line 12
| 徳重線
| 1995
| {{cvt|40.6|km|mi|abbr=on}}
| 35
| 10 cars
|-
|
! colspan="9" | [[Automated guideway transit]]
|-
| style="text-align:left;" |[[Nankō Port Town Line]]
| style="background:#71a7d8; color:white;" | Light Blue
| style="text-align:center;"|{{OMSN|P|00}}
| New Tram
| 南港ポートタウン線
| 1981
| {{cvt|8.7|km|mi|abbr=on}}
| 9
| 4 cars (AGT)
|}

==Rolling stock==

Okami Metro operates a diverse fleet of rolling stock tailored to the specific technical requirements of its lines. Following the 2018 privatization, the company introduced a standardized classification system for its rolling stock, similar to the classification systems used by metro systems in China. This system categorizes trains into four types (A through D) based on car length, width, and capacity, plus a separate category for the AGT fleet. This standardization has streamlined procurement and maintenance, allowing for greater interoperability between lines that share the same type.

The majority of the network utilizes standard third-rail electrification (750 V DC). However, the [[Nagata Line]] and [[Imaichi Line]] utilize overhead catenary systems (1,500 V DC) to accommodate linear motor propulsion, which allows for smaller tunnel diameters and tighter curve radii in the dense older districts of the city. The [[Nankō Port Town Line]] uses 600 V AC three-phase third rail for its rubber-tired AGT vehicles.

===Classification system===

{| class="wikitable" style="margin:auto; text-align:center;"
|-
! Type
! Cars per train
! Train length
! Car width
! Approx. capacity
! Lines
|-
| '''Type A'''
| 10 cars
| {{cvt|200|m|ft|abbr=on}}
| {{cvt|3.0|m|ft|abbr=on}}
| ~1,500
| B, G, K
|-
| '''Type B'''
| 8 cars
| {{cvt|160|m|ft|abbr=on}}
| {{cvt|2.8|m|ft|abbr=on}}
| ~1,200
| A, H, M, N
|-
| '''Type C'''
| 6 cars
| {{cvt|120|m|ft|abbr=on}}
| {{cvt|2.8|m|ft|abbr=on}}
| ~900
| D, S, T
|-
| '''Type D'''
| 5 cars
| {{cvt|100|m|ft|abbr=on}}
| {{cvt|2.6|m|ft|abbr=on}}
| ~750
| C, I
|-
| '''AGT'''
| 4 cars
| {{cvt|45|m|ft|abbr=on}}
| {{cvt|2.4|m|ft|abbr=on}}
| ~300
| P
|}

===Fleet overview===

The rolling stock fleet has evolved through several generations since the system's opening in 1935. The original [[Okami Metro 0 series|0 series]] trains, introduced for the opening of the Miyoshi Line in 1935, were retired in the 1960s and replaced by the [[Okami Metro 1000 series|1000 series]], which served as the second-generation fleet from 1961 through the 1990s before being fully retired. The third-generation [[Okami Metro 2000 series|2000 series]], introduced in 1981, was the mainstay of the Miyoshi and Tozai Lines for over three decades; it was refurbished in 2018 and is currently being phased out in favor of newer stock.

The [[Okami Metro 3000 series|3000 series]], introduced in 1990, was the system's first linear motor train, designed specifically for the Nagata and Imaichi lines. These trains are currently being retired and replaced by 5000 series stock. The [[Okami Metro 100 series|100 series]], introduced in 1981 for the Nankō Port Town Line AGT, was refurbished in 2018 and continues to serve as the sole AGT fleet.

The current mainstay of the fleet is the [[Okami Metro 5000 series|5000 series]], introduced in 2018 following the privatization. Manufactured by [[Okami Heavy Industries]], these trains serve as Type A and Type B stock for the Nanboku, Tokushige, Tokuyama, Asahi, Hitotsubashi, Miyoshi, and Nagata lines. The [[Okami Metro 6000 series|6000 series]], introduced in 2020, serves as Type C stock for the Tedorigawa, Shitayanagi, and Tozai lines. The [[Okami Metro 7000 series|7000 series]], the newest addition introduced in 2025, serves as Type D stock for the Chūō and Imaichi lines.

The flagship of the fleet is the [[Okami Metro 4000 series|4000 series]], introduced in June 2023 on the Miyoshi and Chūō lines. These trains feature a distinctive futuristic design reminiscent of a spacecraft, with hexagonal windows and onboard Wi-Fi integrated with the city's Satori Network. They were specifically commissioned to serve as the face of the transport network for the upcoming Expo. The 4000 series operates as a special variant of Type B and Type D stock, with enhanced passenger amenities and a unique exterior livery.

{| class="wikitable"
! style="width:5em;" |Series
!Image
!Note
|-
|[[Okami Metro 2000 series|2000 series]]
|
|Third-generation fleet introduced 1981. Mainstay of the Miyoshi and Tozai Lines. Refurbished in 2018. Currently being phased out.
|-
|[[Okami Metro 3000 series|3000 series]]
|[[File:Osaka_Subway_31901F_20110913.jpg|160x160px]]
|Linear motor train introduced 1990 for the Nagata and Imaichi Lines. Being retired and replaced by 5000 series stock.
|-
|[[Okami Metro 100 series|100 series]]
|[[File:Osaka_subway_New70.jpg|160x160px]]
|AGT fleet introduced 1981 for the Nankō Port Town Line. Refurbished in 2018.
|-
|[[Okami Metro 4000 series|4000 series]]
|[[File:Osaka_Metro_400.jpg|160x160px]]
|Flagship fleet introduced June 2023. Futuristic design with hexagonal windows and Satori Network WiFi. Operates on the Miyoshi and Chūō Lines.
|-
|[[Okami Metro 5000 series|5000 series]]
|
|Current mainstay fleet introduced 2018. Type A/B stock manufactured by Okami Heavy Industries. Operates on B, G, K, A, H, M, N lines.
|-
|[[Okami Metro 6000 series|6000 series]]
|
|Type C stock introduced 2020. Operates on D, S, T lines.
|-
|[[Okami Metro 7000 series|7000 series]]
|
|Type D stock introduced 2025. Operates on C, I lines.
|}

==Stations and accessibility==

Okami Metro stations are renowned for their integration with the city's environment. Following the 2018 privatization, major hubs like [[Okami Central Station]] and [[Miyoshi-Oike]] were renovated to include massive LED displays, biometric ticketing gates, and improved wayfinding systems. The Satori-AI passenger management system, deployed across the network, provides real-time service information, crowd density monitoring, and personalized route guidance through the Okami Metro mobile application.

[[Universal accessibility|Universal accessibility]] is a standard across all 412 stations. The "One Route" initiative, launched in 2019, ensures that there is at least one barrier-free path from street level to the platform at every station in the network. This includes [[elevator]]s, [[wheelchair ramp]]s, [[tactile paving]], and [[platform screen door]]s. All stations are equipped with [[accessible toilet]]s and [[multipurpose rooms]] for passengers with special needs. As of 2026, 100% of stations have platform screen doors installed, making Okami Metro one of the few systems in the world to achieve full platform edge door coverage.

Station numbering follows a systematic scheme using the {{tl|OMSN}} (Okami Metro Station Number) format, with each station assigned a line code letter and a two-digit sequential number. For example, {{OMSN|M|01}} denotes the first station on the Miyoshi Line, and {{OMSN|P|09}} denotes the ninth station on the Nankō Port Town Line. This system was introduced in 2018 and is displayed on all station signage, train destination indicators, and passenger information materials.

===Station list===

'''

# Add station tables
article += station_tables

# Add the rest of the article
article += r'''
==Safety and security==

Okami Metro maintains a comprehensive safety and security program across its network. All stations are equipped with [[closed-circuit television]] (CCTV) cameras, with over 15,000 cameras monitored in real time from the central control center. Platform screen doors, installed at all 412 stations, have eliminated platform-edge accidents since their full deployment in 2023. The system also employs [[automated external defibrillator]]s (AEDs) at every station, with station staff trained in their use.

The Okami Metro Police Force, a dedicated transit police unit established following the 2018 privatization, patrols the network with approximately 450 officers. The unit is responsible for crime prevention, passenger assistance, and emergency response. In addition to uniformed officers, the network employs plainclothes investigators and utilizes AI-assisted surveillance systems integrated with the Satori-AI platform to detect suspicious behavior and potential security threats.

Emergency preparedness is a major focus of the system's safety program. All stations are designed with multiple evacuation routes, and regular drills are conducted in coordination with the Okami Fire Department and municipal emergency services. The network has implemented earthquake early warning systems that can automatically halt trains in the event of seismic activity, and all underground stations are equipped with smoke extraction systems and emergency ventilation.

==Future developments==

Several extensions and improvements are currently under construction or in planning. The Nagata Line is being extended northward from Komorebi-machi to serve the growing Shigenobu district, with completion expected by 2028. The Tedorigawa Line is planned for a southern extension from Hon-Karasaki to connect with the regional rail network, though this project is still in the environmental assessment phase.

The retirement of the 3000 series linear motor trains is ongoing, with the remaining units expected to be replaced by 5000 series stock by 2027. The 2000 series fleet is also being progressively withdrawn, with the last units scheduled for retirement by 2029. The 4000 series flagship fleet is being expanded, with additional trains on order to allow for wider deployment across the Miyoshi and Chūō lines.

Okami Metro is also investing in digital infrastructure improvements. The Satori-AI system is being upgraded to include predictive maintenance capabilities, using machine learning algorithms to identify potential equipment failures before they occur. The company has announced plans to introduce [[contactless payment]] and [[mobile ticketing]] across the entire network by 2027, phasing out the current magnetic stripe fare cards. Additionally, a new real-time passenger information system is being developed, which will provide个性化 route recommendations and crowd avoidance guidance through the Okami Metro mobile application.

In preparation for the upcoming Expo, several major stations are undergoing renovation to increase capacity and improve passenger flow. Okami Chūō Station, the network's busiest interchange, is receiving additional platforms and a new underground concourse, while Hozumi-Oiwake Station is being expanded to accommodate longer trains on the Asahi Line.

==See also==
* [[Transport in Okaiken]]
* [[List of Okami Metro stations]]
* [[Okaiken National Railways]]

==References==
{{reflist|30em}}

==Notes==
{{notelist|30em}}

{{Metro systems in Okaiken}}

[[Category:Okami Metro| ]]
[[Category:Underground rapid transit in Okaiken]]
[[Category:Okaiken topics]]
[[Category:Okaiken]]
'''

# Write the article
with open('../articles/Okami Metro.mediawiki', 'w', encoding='utf-8') as f:
    f.write(article)

print(f"Article written successfully. Length: {len(article)} characters")
