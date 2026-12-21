import sys
sys.stdout.reconfigure(encoding='utf-8')

with open("B:/02_GIT CONNECTED/wiki/live_List_of_Emperors_of_Okaiken.mediawiki", "r", encoding="utf-8") as f:
    text = f.read()

# Let's find sections for Modern / Saito Restoration / Post-1870
import re
sections = re.findall(r'==+[^=]+==+', text)
for s in sections:
    print(s)

# Let's inspect from Modern era onward
idx = text.find("Modern")
if idx == -1:
    idx = text.find("Saito")
if idx == -1:
    idx = text.find("187")
print(f"\nIndex: {idx}")
if idx != -1:
    print(text[idx:idx+4000])
