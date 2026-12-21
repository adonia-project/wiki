import os
memdir = r"C:\Users\Carl\.letta\agents\agent-f6a113c8-fff0-4942-9905-3d8ccc8b4250\memory"

# push_log
p = os.path.join(memdir, "reference", "wiki", "push_log.md")
src = open(p, encoding="utf-8").read()
entry = """
## 2026-10-08 — Regions of Okaiken
- **Regions of Okaiken** pushed (rev 32808) — 8-region hub article, 12.2K chars. Map "Regions of Okaiken.svg" uploaded (SVG).
- Canon confirmed by user: 8 regions (Tokami/Urakawa/Ishijima/Miseto/Soma/Nakayagikoshu/Sanzu/Nankai), no "Okami region"; populations rescaled to live infobox (89,608,133 census 2025 / 89,562,228 est 2026) — decline canon.
- Build: `maps/regions/build_regions.py` (+check_contiguity.py). Rescaled per-prefecture CSV ready for the 48-article sweep.
"""
open(p, "a", encoding="utf-8").write(entry)

# active_quest — append to Pending section
p2 = os.path.join(memdir, "system", "active_quest.md")
src2 = open(p2, encoding="utf-8").read()
src2 = src2.replace(
"""- **Zong naming sweep**: ~20 wiki files need "Zongese"/"Zongian" → "Zong" correction (see [[system/world_state]])""",
"""- **Zong naming sweep**: ~20 wiki files need "Zongese"/"Zongian" → "Zong" correction (see [[system/world_state]])
- **Population/region sweep (2026-10-08)**: Apply `maps/regions/rescaled_prefectures.csv` to Prefectures of Okaiken table + 48 prefecture articles; fix region fields (Iwate→Tokami, Saitama→Soma, Seto→Miseto, Kurosaki→Nakayagikoshu, Miyagi→Tokami); fix live infobox density 386.2→447.3/km²
- **Region articles**: 8 red links from "Regions of Okaiken" (rev 32808) — Tokami, Urakawa, Ishijima, Miseto, Soma, Nakayagikoshu, Sanzu, Nankai region articles TBD""")
open(p2, "w", encoding="utf-8").write(src2)
print("push_log + active_quest updated")

# shared okaiken repo
shared = os.path.join(memdir, "..", "okaiken", "canon", "world_state.md")
shared = os.path.abspath(shared)
if os.path.exists(shared):
    block = """

## Regions + Population Canon (2026-10-08)
- **8 regions canon** (Regions of Okaiken rev 32808): Tokami 都見 (8 prefs), Urakawa 浦川 (4), Ishijima 石島 (13), Miseto 三瀬戸 (5), Soma 相馬 (2), Nakayagikoshu 中八木甲州 (4), Sanzu 三途 (4), Nankai 南海 (8). Mutsu/Suzuka regions dissolved in the in-universe "2026 regional scheme revision". No "Okami region" exists.
- **Population**: 89,562,228 (2026 est) / 89,608,133 (2025 census) — DECLINE canon. Prefecture-level rescaled set in `maps/regions/rescaled_prefectures.csv` (B: drive).
"""
    open(shared, "a", encoding="utf-8").write(block)
    print("shared world_state updated")
else:
    print("shared world_state not found:", shared)
