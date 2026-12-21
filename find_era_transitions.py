import sys
sys.stdout.reconfigure(encoding='utf-8')

with open("B:/02_GIT CONNECTED/wiki/live_List_of_Prime_Ministers_of_Okaiken.mediawiki", "r", encoding="utf-8") as f:
    text = f.read()

lines = text.splitlines()
for i, l in enumerate(lines):
    for yr in ["1900", "1912", "1926", "1970", "2000", "2011"]:
        if yr in l and ("took office" in l.lower() or "left office" in l.lower() or "| 19" in l or "| 20" in l or "|" + yr in l or " " + yr in l):
            if any(month in l for month in ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]):
                print(f"Line {i+1} [{yr}]: {l}")
