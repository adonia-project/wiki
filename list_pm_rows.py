import sys
sys.stdout.reconfigure(encoding='utf-8')

with open("B:/02_GIT CONNECTED/wiki/live_List_of_Prime_Ministers_of_Okaiken.mediawiki", "r", encoding="utf-8") as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if l.startswith("!rowspan") or l.startswith("! rowspan"):
        print(f"Line {i+1}: {l.strip()}")
        # print the name line following it
        for j in range(i+1, min(len(lines), i+6)):
            if "'''[[" in lines[j]:
                print(f"   Name: {lines[j].strip()}")
                break
            if "|18" in lines[j] or "|19" in lines[j] or "|20" in lines[j]:
                print(f"   Date: {lines[j].strip()}")
