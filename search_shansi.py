import sys
sys.stdout.reconfigure(encoding='utf-8')

for fname in ["live_List_of_Prime_Ministers_of_Okaiken.mediawiki", "live_List_of_Prime_Ministers_of_Okaiken_by_time_in_office.mediawiki"]:
    with open(f"B:/02_GIT CONNECTED/wiki/{fname}", "r", encoding="utf-8") as f:
        text = f.read()
    
    print(f"=== {fname} ===")
    lines = text.splitlines()
    for i, l in enumerate(lines):
        if "shansi" in l.lower():
            print(f"  Line {i+1} [Shansi]: {l}")
        if "sansi" in l.lower():
            print(f"  Line {i+1} [Sansi]: {l}")
