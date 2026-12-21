import re
p = r"C:\Users\Carl\.letta\agents\agent-f6a113c8-fff0-4942-9905-3d8ccc8b4250\memory\reference\wiki\push_log.md"
with open(p, encoding="utf-8", newline="") as f:
    t = f.read()
m = re.search(r"<<<<<<< Updated upstream\n(.*?)=======\n(.*?)>>>>>>> Stashed changes\n", t, re.S)
assert m, "no conflict markers"
resolved = m.group(1) + m.group(2)
t = t.replace(m.group(0), resolved)
with open(p, "w", encoding="utf-8", newline="\n") as f:
    f.write(t)
print("resolved; markers left:", t.count("<<<<<<<"))
