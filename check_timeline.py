import sys
sys.stdout.reconfigure(encoding='utf-8')

with open("B:/02_GIT CONNECTED/wiki/live_List_of_Prime_Ministers_of_Okaiken.mediawiki", "r", encoding="utf-8") as f:
    text = f.read()

timeline_start = text.find("==Timeline==")
timeline_end = text.find("==Relations between Sanese prime ministers==")
timeline_text = text[timeline_start:timeline_end]

for line in timeline_text.splitlines():
    if any(k in line.lower() for k in ["era", "shansi", "sansi", "emperor", "goshoko", "shoko", "wakayama", "taisho", "saito", "jutsu"]):
        print(line[:100])
