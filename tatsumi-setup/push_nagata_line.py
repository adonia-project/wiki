import json
import requests
import sys

sys.stdout.reconfigure(encoding='utf-8')

# Load credentials
with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

wiki_url = config['wiki']['url']
bot_username = config['wiki']['bot_username']
bot_password = config['wiki']['bot_password']

# Updated article content
article_content = r"""{{Short description|Metro line in Okami, Okaiken}}
{{Infobox rail line
| logo = Okami Metro Nagata line symbol.svg
| logosize = 50px
| name = Nagata Line
| color = ff0099
| mapcolor = Pink ({{color box|#ff0099|border=darkgray}})
| type = [[Rapid transit]]
| system = [[Okami Metro]]
| status = Operating
| locale = [[Okami]], [[Okaiken]]
| terminals = [[Toji-cho]]<br>[[Komorebi-machi]]
| stations = 38
| start = [[Toji-cho]]
| end = [[Komorebi-machi]]
| open = 1990
| owner = [[Okami Metro Co., Ltd.]]
| operator = [[Okami Metro Co., Ltd.]]
| stock = [[Okami Metro 5000 series|5000 series]], [[Okami Metro 4000 series|4000 series]]
| track gauge = {{RailGauge|sg|allk=on}}
| el = 1,500 V DC [[overhead catenary]]
| length = {{cvt|62.3|km|mi|abbr=on}}
| speed = {{cvt|80|km/h|mph|abbr=on}}
| ridership = 1,450,000 (FY2025)<ref name="balance_sheet">{{cite web |url=http://www.kotsu.city.okami.lg.jp/business/management |title=Budget and Ridership Report |publisher=Okami Metro Co., Ltd. |language=ja |access-date=January 28, 2026}}</ref>
}}

The {{nihongo|'''Nagata Line'''|長田線|Nagata-sen}} is a [[rapid transit]] line operated by [[Okami Metro Co., Ltd.]] in [[Okami]], [[Okaiken]]. It is designated as '''Line 7''' of the Okami Metro network and is distinguished by its pink color ({{color box|#ff0099|border=darkgray}}). At {{cvt|62.3|km|mi|abbr=on}} with 38 stations, it is the longest line in the Okami Metro network and one of the longest metro lines on the planet [[Adonia]]. The line runs from [[Toji-cho]] in the far north to [[Komorebi-machi]] in the south, traversing a diverse range of districts from the suburban outskirts of [[Karasaki]] through the urban core and into the southern districts of [[Shigenobu]].

The Nagata Line is notable for its historical use of [[linear motor]] technology. When it opened in 1990, the line was equipped with the [[Okami Metro 70 series|70 series]] linear motor trains, which were among the first linear motor trains deployed on the Okami Metro network. The linear motor technology was chosen to allow for smaller tunnel bore diameters, which was particularly important for the line's route through the dense, older districts of central Okami where deep-bore tunneling was required. In subsequent years, the line was upgraded to standard 8-car '''Type B''' trains, and the 70 series was retired.

The line serves 13 major interchange hubs, making it one of the most connected lines in the network. Key interchanges include connections to the {{OMSN|H|00}} [[Hitotsubashi Line]] at [[Hana-cho (H)|Hana-cho]] and [[Mokkou-machi (H)|Mokkou-machi]], the {{OMSN|I|00}} [[Imaichi Line]] and {{OMSN|D|00}} [[Tedorigawa Line]] at [[Amatsumara-machi (N)|Amatsumara-machi]], the {{OMSN|S|00}} [[Shitayanagi Line]] at [[Kashi (N)|Kashi]], [[Shou (S)|Shou]], and [[Byakudou-cho (S)|Byakudou-cho]], the {{OMSN|C|00}} [[Chūō Line (Okami)|Chūō Line]] at [[Shiokaze-machi (C)|Shiokaze-machi]] and [[Ajisai-machi (C)|Ajisai-machi]], the {{OMSN|B|00}} [[Nanboku Line (Okami)|Nanboku Line]] at [[Tokushige (B)|Tokushige]], the {{OMSN|M|00}} [[Miyoshi Line]] and {{OMSN|T|00}} [[Tozai Line (Okami)|Tozai Line]] at [[Rokumanji (M)|Rokumanji]], the {{OMSN|K|00}} [[Tokuyama Line (Okami Metro)|Tokuyama Line]] at [[Kuninushi (K)|Kuninushi]], the {{OMSN|A|00}} [[Asahi Line]] and {{OMSN|G|00}} [[Tokushige Line]] at [[Takagawa (A)|Takagawa]], and the {{OMSN|I|00}} [[Imaichi Line]] at [[Minami-Sasame (N)|Minami-Sasame]].

==History==

===Planning and linear motor technology===
The Nagata Line was conceived in the early 1980s as part of the third major expansion phase of the Okami Municipal Subway. By this time, the existing six-line network was experiencing severe congestion, and the Municipal Transportation Bureau identified the need for a long-distance radial line that would connect the far northern and southern suburbs with the city center. The route was designed to pass through some of the oldest and most densely built-up districts of Okami, including the historic [[Nagata]] ward, from which the line takes its name.

The decision to use [[linear motor]] technology was driven by the geological and urban constraints of the route. The line needed to pass beneath dense historic districts where deep-bore tunneling was required, and the smaller tunnel bore diameter made possible by linear motor trains — which have a lower profile than conventional rotary-motor trains — significantly reduced construction costs and disruption to surface structures. The [[Okami Metro 70 series|70 series]] linear motor trains were developed specifically for this line by [[Okami Heavy Industries]], marking the first deployment of linear motor technology on the Okami Metro network.

===Opening and early operations===
The Nagata Line opened on {{date|1990|df=y}}, initially operating between [[Toji-cho]] and [[Rokumanji (N)|Rokumanji]] stations. The opening was a significant milestone for the Okami Municipal Subway, as it introduced linear motor technology to the network and provided the first direct rapid transit connection between the northern suburbs of [[Karasaki]] and the central city. The 70 series trains operated in 6-car formations, reflecting the smaller platform dimensions associated with linear motor infrastructure.

The southern extension from Rokumanji to [[Komorebi-machi]] was completed in stages over the following decade, with the full 38-station, {{cvt|62.3|km|mi|abbr=on}} line reaching its current configuration in the early 2000s. This extension brought the line through the southern wards of [[Minami]], [[Tama]], [[Chiyoda]], [[Nagata]], [[Habu]], and [[Shigenobu]], serving both densely populated urban neighborhoods and developing suburban areas.

===Upgrading to Type B and expansion===
By the late 2000s, the limitations of the linear motor 70 series trains had become apparent. The smaller car size constrained passenger capacity, and the linear motor technology, while innovative, resulted in higher maintenance costs compared to conventional rotary-motor trains. As passenger demand on the Nagata Line continued to grow, the Municipal Transportation Bureau made the decision to upgrade the line to standard 8-car '''Type B''' trains.

The upgrade required extensive platform modifications at all 38 stations, including platform extensions and height adjustments to accommodate the larger Type B trains. The overhead catenary system ({{1,500 V DC}}) was retained, as it had been installed for the linear motor trains and was compatible with the new rolling stock. The [[Okami Metro 70 series|70 series]] was gradually retired and replaced by the [[Okami Metro 5000 series|5000 series]] Type B trains, manufactured by [[Okami Heavy Industries]]. The 5000 series Type B trains are 8-car formations with a total length of approximately {{cvt|160|m|ft|abbr=on}} and a car width of {{cvt|2.8|m|ft|abbr=on}}.

In 2023, the flagship [[Okami Metro 4000 series|4000 series]] trains were also introduced on the Nagata Line as part of the system-wide modernization program. The 4000 series features a distinctive futuristic design with hexagonal windows and onboard Wi-Fi integrated with the city's Satori Network.

The line was also expanded with the addition of new stations at [[Kashi (N)|Kashi]] and [[Higashi-Yamada]], serving growing residential developments in the [[Sugamo]] and [[Higashi]] wards respectively. These additions brought the total station count to its current 38.

==Stations==

''長田線'', Line 7. 38 stations, {{cvt|62.3|km|mi|abbr=on}}. Opened 1990. 8 cars (Type B).

{| class="wikitable sortable" style="margin:auto; text-align:center;"
! # !! Station !! Sanese !! Location !! Interchange
|-
| {{OMSN|N|01}} || Toji-cho || 冬至町 || Karasaki-ku, Okami || 
|-
| {{OMSN|N|02}} || Arashiyama-cho || 嵐山町 || Karasaki-ku, Okami || 
|-
| {{OMSN|N|03}} || Asakaze-machi || 朝風町 || Karasaki-ku, Okami || 
|-
| {{OMSN|N|04}} || Iwagami || 岩神 || Mitsu-Minato-ku, Okami || 
|-
| {{OMSN|N|05}} || Shippou-machi || 七宝町 || Mitsu-Minato-ku, Okami || 
|-
| {{OMSN|N|06}} || Mitsu-Minato || 三津港 || Mitsu-Minato-ku, Okami || [[OR Yamagata Line]]
|-
| {{OMSN|N|07}} || Hana-cho || 花町 || Mitsu-Minato-ku, Okami || {{OMSN|H|33}} [[Hitotsubashi Line]]
|-
| {{OMSN|N|08}} || Hiryu-bashi || 飛龍橋 || Mitsu-Minato-ku, Okami || [[OR Okami-Tobu Line]]
|-
| {{OMSN|N|09}} || Amatsumara-machi || 天津麻羅町 || Mitsu-Minato-ku, Okami || {{OMSN|I|05}} [[Imaichi Line]]<br>{{OMSN|D|29}} [[Tedorigawa Line]]
|-
| {{OMSN|N|10}} || Iwakura || 磐座 || Sugamo-ku, Okami || 
|-
| {{OMSN|N|11}} || Kashi || 樫 || Sugamo-ku, Okami || {{OMSN|S|11}} [[Shitayanagi Line]]
|-
| {{OMSN|N|12}} || Asuka-jima || 飛鳥 || Sugamo-ku, Okami || 
|-
| {{OMSN|N|13}} || Higan || 彼岸 || Minato-ku, Okami || 
|-
| {{OMSN|N|14}} || Tochigi || 栃木 || Minato-ku, Okami || 
|-
| {{OMSN|N|15}} || Shiokaze-machi || 潮風町 || Minato-ku, Okami || {{OMSN|C|25}} [[Chūō Line (Okami)|Chūō Line]]
|-
| {{OMSN|N|16}} || Hikari || 光 || Rokumanji-ku, Okami || 
|-
| {{OMSN|N|17}} || Tokushige || 我龍橋 || Rokumanji-ku, Okami || {{OMSN|B|22}} [[Nanboku Line]]<br>{{OMSN|D|22}} [[Tedorigawa Line]]
|-
| {{OMSN|N|18}} || Rokumanji || 六万寺 || Rokumanji-ku, Okami || {{OMSN|M|31}} [[Miyoshi Line]]<br>{{OMSN|T|50}} [[Tozai Line (Okami)|Tozai Line]]
|-
| {{OMSN|N|19}} || Yamada || 山田 || Rokumanji-ku, Okami || 
|-
| {{OMSN|N|20}} || Aigawa || 相川 || Higashi-ku, Okami || 
|-
| {{OMSN|N|21}} || Higashi-Yamada || 東山田 || Higashi-ku, Okami || 
|-
| {{OMSN|N|22}} || Kuninushi || 国主 || Higashi-ku, Okami || {{OMSN|K|15}} [[Tokuyama Line]]
|-
| {{OMSN|N|23}} || Takagawa || 高川 || Minami-ku, Okami || {{OMSN|A|14}} [[Asahi Line]]<br>{{OMSN|G|28}} [[Tokushige Line]]<br>[[OR Okami Loop Line]]
|-
| {{OMSN|N|24}} || Kagura || 神楽 || Minami-ku, Okami || [[OR Main Line]]
|-
| {{OMSN|N|25}} || Minami-Sasame || 南佐々目 || Minami-ku, Okami || {{OMSN|I|23}} [[Imaichi Line]]
|-
| {{OMSN|N|26}} || Shou || 庄 || Minami-ku, Okami || {{OMSN|S|21}} [[Shitayanagi Line]]
|-
| {{OMSN|N|27}} || Byakudou-cho || 白檀町 || Tama-ku, Okami || {{OMSN|S|20}} [[Shitayanagi Line]]<br>{{OMSN|D|12}} [[Tedorigawa Line]]
|-
| {{OMSN|N|28}} || Byakudou-cho || 百道町 || Chiyoda-ku, Okami || {{OMSN|C|13}} [[Chūō Line (Okami)|Chūō Line]]
|-
| {{OMSN|N|29}} || Mokkou-machi || 木香町 || Nagata-ku, Okami || {{OMSN|H|18}} [[Hitotsubashi Line]]
|-
| {{OMSN|N|30}} || Nagata || 永田 || Nagata-ku, Okami || 
|-
| {{OMSN|N|31}} || Suzuran || 鈴蘭 || Nagata-ku, Okami || 
|-
| {{OMSN|N|32}} || Hamakaze || 浜風 || Nagata-ku, Okami || 
|-
| {{OMSN|N|33}} || Asuka-yama || 飛鳥山 || Habu-ku, Okami || 
|-
| {{OMSN|N|34}} || Habu || 生首 || Habu-ku, Okami || 
|-
| {{OMSN|N|35}} || Houjou-machi || 方丈町 || Shigenobu-ku, Okami || 
|-
| {{OMSN|N|36}} || Shigenobu || 重信 || Shigenobu-ku, Okami || 
|-
| {{OMSN|N|37}} || Suzuran-cho || 鈴蘭町 || Shigenobu-ku, Okami || [[OR Fukushima Line]]
|-
| {{OMSN|N|38}} || Komorebi-machi || 木漏れ日町 || Shigenobu-ku, Okami || 
|}

==Rolling stock==

The Nagata Line currently operates two types of rolling stock, both classified as '''Type B''' (8-car, {{cvt|160|m|ft|abbr=on}}, {{cvt|2.8|m|ft|abbr=on}} wide):

* '''[[Okami Metro 5000 series|5000 series]]''': Introduced in 2018 as part of the system-wide fleet replacement following privatization. Manufactured by [[Okami Heavy Industries]], the 5000 series Type B trains replaced the legacy linear motor 70 series and provided significantly increased passenger capacity. The trains feature energy-efficient propulsion, regenerative braking, and the Satori-AI integrated passenger management system.
* '''[[Okami Metro 4000 series|4000 series]]''': Introduced in 2023 as the flagship fleet of the Okami Metro network. The 4000 series features a distinctive futuristic design with hexagonal windows and onboard Wi-Fi integrated with the city's Satori Network. These trains were specifically commissioned to serve as the face of the transport network.

===Historical rolling stock===

* '''[[Okami Metro 70 series|70 series]]''': The original linear motor train used on the Nagata Line from its opening in 1990. The 70 series was developed by [[Okami Heavy Industries]] as one of the first linear motor trains deployed on the Okami Metro network. The trains operated in shorter formations and had a lower profile than conventional trains to accommodate the smaller tunnel bore diameter. The 70 series was retired following the line's upgrade to Type B trains.
* '''[[Okami Metro 3000 series|3000 series]]''': A legacy linear motor train that also operated on the Nagata Line. The 3000 series is being retired as the line completes its transition to standard Type B rolling stock.

{| class="wikitable"
! No. !! Station name !! Kanji !! Location !! Interchange
|-
| {{OMSN|N|01}} || Toji-cho || 冬至町 || Karasaki-ku, Okami || 
|-
| {{OMSN|N|02}} || Arashiyama-cho || 嵐山町 || Karasaki-ku, Okami || 
|-
| {{OMSN|N|03}} || Asakaze-machi || 朝風町 || Karasaki-ku, Okami || 
|-
| {{OMSN|N|04}} || Iwagami || 岩神 || Mitsu-Minato-ku, Okami || 
|-
| {{OMSN|N|05}} || Shippou-machi || 七宝町 || Mitsu-Minato-ku, Okami || 
|-
| {{OMSN|N|06}} || Mitsu-Minato || 三津港 || Mitsu-Minato-ku, Okami || [[OR Yamagata Line]]
|-
| {{OMSN|N|07}} || Hana-cho || 花町 || Mitsu-Minato-ku, Okami || {{OMSN|H|33}} [[Hitotsubashi Line]]
|-
| {{OMSN|N|08}} || Hiryu-bashi || 飛龍橋 || Mitsu-Minato-ku, Okami || [[OR Okami-Tobu Line]]
|-
| {{OMSN|N|09}} || Amatsumara-machi || 天津麻羅町 || Mitsu-Minato-ku, Okami || {{OMSN|I|05}} [[Imaichi Line]]<br>{{OMSN|D|29}} [[Tedorigawa Line]]
|-
| {{OMSN|N|10}} || Iwakura || 磐座 || Sugamo-ku, Okami || 
|-
| {{OMSN|N|11}} || Kashi || 樫 || Sugamo-ku, Okami || {{OMSN|S|11}} [[Shitayanagi Line]]
|-
| {{OMSN|N|12}} || Asuka-jima || 飛鳥 || Sugamo-ku, Okami || 
|-
| {{OMSN|N|13}} || Higan || 彼岸 || Minato-ku, Okami || 
|-
| {{OMSN|N|14}} || Tochigi || 栃木 || Minato-ku, Okami || 
|-
| {{OMSN|N|15}} || Shiokaze-machi || 潮風町 || Minato-ku, Okami || {{OMSN|C|25}} [[Chūō Line (Okami)|Chūō Line]]
|-
| {{OMSN|N|16}} || Hikari || 光 || Rokumanji-ku, Okami || 
|-
| {{OMSN|N|17}} || Tokushige || 我龍橋 || Rokumanji-ku, Okami || {{OMSN|B|22}} [[Nanboku Line]]<br>{{OMSN|D|22}} [[Tedorigawa Line]]
|-
| {{OMSN|N|18}} || Rokumanji || 六万寺 || Rokumanji-ku, Okami || {{OMSN|M|31}} [[Miyoshi Line]]<br>{{OMSN|T|50}} [[Tozai Line (Okami)|Tozai Line]]
|-
| {{OMSN|N|19}} || Yamada || 山田 || Rokumanji-ku, Okami || 
|-
| {{OMSN|N|20}} || Aigawa || 相川 || Higashi-ku, Okami || 
|-
| {{OMSN|N|21}} || Higashi-Yamada || 東山田 || Higashi-ku, Okami || 
|-
| {{OMSN|N|22}} || Kuninushi || 国主 || Higashi-ku, Okami || {{OMSN|K|15}} [[Tokuyama Line]]
|-
| {{OMSN|N|23}} || Takagawa || 高川 || Minami-ku, Okami || {{OMSN|A|14}} [[Asahi Line]]<br>{{OMSN|G|28}} [[Tokushige Line]]<br>[[OR Okami Loop Line]]
|-
| {{OMSN|N|24}} || Kagura || 神楽 || Minami-ku, Okami || [[OR Main Line]]
|-
| {{OMSN|N|25}} || Minami-Sasame || 南佐々目 || Minami-ku, Okami || {{OMSN|I|23}} [[Imaichi Line]]
|-
| {{OMSN|N|26}} || Shou || 庄 || Minami-ku, Okami || {{OMSN|S|21}} [[Shitayanagi Line]]
|-
| {{OMSN|N|27}} || Byakudou-cho || 白檀町 || Tama-ku, Okami || {{OMSN|S|20}} [[Shitayanagi Line]]<br>{{OMSN|D|12}} [[Tedorigawa Line]]
|-
| {{OMSN|N|28}} || Byakudou-cho || 百道町 || Chiyoda-ku, Okami || {{OMSN|C|13}} [[Chūō Line (Okami)|Chūō Line]]
|-
| {{OMSN|N|29}} || Mokkou-machi || 木香町 || Nagata-ku, Okami || {{OMSN|H|18}} [[Hitotsubashi Line]]
|-
| {{OMSN|N|30}} || Nagata || 永田 || Nagata-ku, Okami || 
|-
| {{OMSN|N|31}} || Suzuran || 鈴蘭 || Nagata-ku, Okami || 
|-
| {{OMSN|N|32}} || Hamakaze || 浜風 || Nagata-ku, Okami || 
|-
| {{OMSN|N|33}} || Asuka-yama || 飛鳥山 || Habu-ku, Okami || 
|-
| {{OMSN|N|34}} || Habu || 生首 || Habu-ku, Okami || 
|-
| {{OMSN|N|35}} || Houjou-machi || 方丈町 || Shigenobu-ku, Okami || 
|-
| {{OMSN|N|36}} || Shigenobu || 重信 || Shigenobu-ku, Okami || 
|-
| {{OMSN|N|37}} || Suzuran-cho || 鈴蘭町 || Shigenobu-ku, Okami || [[OR Fukushima Line]]
|-
| {{OMSN|N|38}} || Komorebi-machi || 木漏れ日町 || Shigenobu-ku, Okami || 
|}

==See also==
* [[Okami Metro]]
* [[List of Okami Metro stations]]
* [[Okami Heavy Industries]]
* [[Linear motor]]
* [[Transport in Okami]]

==References==
{{Reflist}}

[[Category:Okami Metro]]
[[Category:Okaiken railways]]
[[Category:Railway lines opened in 1990]]
[[Category:Linear motor railways]]
[[Category:Standard gauge railways in Okaiken]]"""

# Login and get edit token
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/1.0 (Letta Code)'})

# Step 1: Login
print("Logging in to TALOD wiki...")
login_params = {
    'action': 'query',
    'meta': 'tokens',
    'type': 'login',
    'format': 'json'
}
resp = session.post(wiki_url, data=login_params)
login_token = resp.json()['query']['tokens']['logintoken']
print(f"  Got login token")

login_data = {
    'action': 'login',
    'lgname': bot_username,
    'lgpassword': bot_password,
    'lgtoken': login_token,
    'format': 'json'
}
resp = session.post(wiki_url, data=login_data)
login_result = resp.json()
if login_result['login']['result'] != 'Success':
    print(f"  Login failed: {login_result}")
    sys.exit(1)
print("  Login successful")

# Step 2: Get edit token
print("Getting edit token...")
token_params = {
    'action': 'query',
    'meta': 'tokens',
    'format': 'json'
}
resp = session.post(wiki_url, data=token_params)
edit_token = resp.json()['query']['tokens']['csrftoken']
print(f"  Got edit token")

# Step 3: Push the article
print("Pushing article to wiki...")
edit_data = {
    'action': 'edit',
    'title': 'Nagata Line',
    'text': article_content,
    'summary': 'Updated infobox format, table format, transfers',
    'token': edit_token,
    'format': 'json',
    'bot': '1'
}
resp = session.post(wiki_url, data=edit_data)
result = resp.json()
if 'edit' in result and result['edit']['result'] == 'Success':
    print(f"  Article pushed successfully!")
    print(f"  Page ID: {result['edit'].get('pageid', 'N/A')}")
    print(f"  Title: {result['edit'].get('title', 'N/A')}")
else:
    print(f"  Edit failed: {result}")
    sys.exit(1)

print("Done!")
