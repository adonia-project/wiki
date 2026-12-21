import sys
sys.stdout.reconfigure(encoding='utf-8')

with open("B:/02_GIT CONNECTED/wiki/live_List_of_Prime_Ministers_of_Okaiken.mediawiki", "r", encoding="utf-8") as f:
    lines = f.readlines()

for i in range(418, 470):
    print(f"L{i+1}: {lines[i].strip()}")
