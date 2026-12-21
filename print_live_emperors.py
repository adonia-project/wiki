import sys
sys.stdout.reconfigure(encoding='utf-8')

with open("B:/02_GIT CONNECTED/wiki/live_List_of_Emperors_of_Okaiken.mediawiki", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find("Modern Empire & State (1870–Present)")
print(text[idx:])
