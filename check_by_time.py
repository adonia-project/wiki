import re, sys
sys.stdout.reconfigure(encoding='utf-8')

with open("B:/02_GIT CONNECTED/wiki/live_List_of_Prime_Ministers_of_Okaiken_by_time_in_office.mediawiki", "r", encoding="utf-8") as f:
    text = f.read()

for word in ["shansi", "wakayama", "shoko", "shōkō", "taisho", "taishō", "democracy", "era"]:
    matches = list(re.finditer(word, text, re.IGNORECASE))
    print(f"Word '{word}': {len(matches)} matches")
    for m in matches[:5]:
        start = max(0, m.start() - 30)
        end = min(len(text), m.end() + 30)
        print("   ", text[start:end].replace("\n", " "))
