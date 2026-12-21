import sys
sys.stdout.reconfigure(encoding='utf-8')

with open("B:/02_GIT CONNECTED/wiki/articles/Countries/Okaiken/Sanese Era Names.mediawiki", "r", encoding="utf-8") as f:
    text = f.read()

lines = text.splitlines()
for i, l in enumerate(lines):
    if any(k in l.lower() for k in ["saito", "taisho", "taishō", "shōkō", "shoko", "wakayama", "jutsu", "modern"]):
        print(f"L{i+1}: {l[:100]}")
