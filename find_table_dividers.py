import sys, re
sys.stdout.reconfigure(encoding='utf-8')

with open("B:/02_GIT CONNECTED/wiki/live_List_of_Prime_Ministers_of_Okaiken.mediawiki", "r", encoding="utf-8") as f:
    text = f.read()

lines = text.splitlines()
for i in range(67, 1187):
    line = lines[i]
    if line.startswith("!") or line.startswith("|-") or line.startswith("|colspan"):
        # print if it looks like a section divider header in the table
        if "colspan" in line and ("era" in line.lower() or "republic" in line.lower() or "democracy" in line.lower() or "restoration" in line.lower() or "century" in line.lower()):
            print(f"Line {i+1}: {line}")
        elif line.startswith("!") and ("colspan" in line or "era" in line.lower() or "century" in line.lower()):
            print(f"Line {i+1}: {line}")
