import sys
sys.stdout.reconfigure(encoding='utf-8')

with open("B:/02_GIT CONNECTED/wiki/live_Sanese_Era_Names.mediawiki", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("Modern Empire & State (1870 – Present)")
if idx == -1:
    idx = text.find("Modern Empire")
print(text[idx:])
