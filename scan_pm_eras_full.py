import sys, re
sys.stdout.reconfigure(encoding='utf-8')

with open("B:/02_GIT CONNECTED/wiki/live_List_of_Prime_Ministers_of_Okaiken.mediawiki", "r", encoding="utf-8") as f:
    text = f.read()

lines = text.splitlines()
for i, l in enumerate(lines):
    # check for section headers
    if l.startswith("="):
        print(f"L{i+1}: {l}")
    # check for era or emperor mentions
    elif any(k in l.lower() for k in ["saito era", "go-shōkō", "goshoko", "wakayama", "taisho", "taishō", "shōkō", "shoko", "jutsu era", "federal republic"]):
        print(f"L{i+1}: {l[:110]}")
