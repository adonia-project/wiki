import sys, re
sys.stdout.reconfigure(encoding='utf-8')

with open("B:/02_GIT CONNECTED/wiki/live_List_of_Prime_Ministers_of_Okaiken.mediawiki", "r", encoding="utf-8") as f:
    text = f.read()

# Find headers and tables in List of Prime Ministers
lines = text.splitlines()
for i, l in enumerate(lines):
    if l.startswith("=") or "era" in l.lower() or "emperor" in l.lower() or "saito" in l.lower() or "taisho" in l.lower() or "shoko" in l.lower() or "jutsu" in l.lower() or "showa" in l.lower() or "heisei" in l.lower() or "reiwa" in l.lower() or "meiji" in l.lower():
        if l.startswith("=") or l.startswith("!") or l.startswith("|") or l.startswith("{"):
            print(f"L{i+1}: {l[:100]}")
