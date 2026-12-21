import re

with open("B:/02_GIT CONNECTED/wiki/live_List_of_Prime_Ministers_of_Okaiken.mediawiki", "r", encoding="utf-8") as f:
    text = f.read()

matches = re.finditer(r'shansi', text, re.IGNORECASE)
for m in matches:
    start = max(0, m.start() - 50)
    end = min(len(text), m.end() + 50)
    print("Match:", text[start:end].replace("\n", " "))
