import sys
sys.stdout.reconfigure(encoding='utf-8')

with open("B:/02_GIT CONNECTED/wiki/live_List_of_Prime_Ministers_of_Okaiken.mediawiki", "r", encoding="utf-8") as f:
    text = f.read()

import re
matches = re.findall(r'.{0,50}(?:Saito Era|Go-Shōkō Democracy|Wakayama Era|Jutsu Restoration).{0,50}', text)
for m in matches:
    print(m.strip())
