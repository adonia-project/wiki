import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MEM = r"C:\Users\Carl\.letta\agents\agent-f6a113c8-fff0-4942-9905-3d8ccc8b4250\memory"
p = MEM + r"\system\active_quest.md"
with open(p, encoding="utf-8", newline="") as f:
    t = f.read()
old = "**Region articles DONE (2026-10-20, revs 34025-34042)**: All 8 region articles created (Tokami, Urakawa, Ishijima, Miseto, Soma, Nakayagikoshu, Sanzu, Nankai) + Template:Infobox region + updated Template:Regions and administrative divisions of Okaiken (8-region canon, Hirogawa dupe fixed, Shimabara added) + 8 region navboxes. See push_log 2026-10-20."
new = old + " **Locator maps DONE (same day, revs 34051-34059)**: 8 per-region `Location of {Region} region.png` locator maps generated (GIS-derived, canon region colors, Nankai uses darker #8c9094 variant), uploaded, embedded in infoboxes; shared 8-region map moved to Geography sections. Template:Infobox region fixed rev 34059 (was rendering empty - must call {{Infobox}} wrapper, not raw #invoke; see push_log)."
assert old in t, "anchor not found"
t = t.replace(old, new)
with open(p, "w", encoding="utf-8", newline="\n") as f:
    f.write(t)
print("active_quest updated")
