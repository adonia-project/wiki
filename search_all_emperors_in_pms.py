import sys, re
sys.stdout.reconfigure(encoding='utf-8')

with open("B:/02_GIT CONNECTED/wiki/live_List_of_Prime_Ministers_of_Okaiken.mediawiki", "r", encoding="utf-8") as f:
    text = f.read()

terms = ["Wakayama", "Go-Shōkō", "Shōkō", "Taishō", "Taisho", "Saito", "Jutsu"]
for term in terms:
    matches = [m.start() for m in re.finditer(re.escape(term), text, re.IGNORECASE)]
    print(f"Term '{term}': {len(matches)} occurrences")
    for pos in matches:
        start = max(0, pos - 40)
        end = min(len(text), pos + 60)
        print("  ", text[start:end].replace("\n", " "))
