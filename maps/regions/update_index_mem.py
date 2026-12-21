import os
memdir = r"C:\Users\Carl\.letta\agents\agent-f6a113c8-fff0-4942-9905-3d8ccc8b4250\memory"
p = os.path.join(memdir, "reference", "okaiken", "prefectures_index.md")
src = open(p, encoding="utf-8").read()

canon_block = """## CANON REGION SCHEME (user-confirmed 2026-10-08, REVISED to 8 regions)
**Hub article pushed: "Regions of Okaiken" rev 32808. Map: "Regions of Okaiken.svg".**
- **Tokami** (都見, #c0e0d0): Okami Metropolis, Miyagi, Fukushima, Akita, Iwate, Yamagata, Yonezawa, Tokuyama (8) — 36,473,837 (40.7%)
- **Urakawa** (浦川, #d0f0c0): Okazaki, Hirogawa, Kofu, Ishiwara (4) — 3,479,972
- **Ishijima** (石島, #c0d0f0): 13 prefs incl. Suzuka + Ogasawara (Mujima Is. affiliate) — 17,641,007
- **Miseto** (三瀬戸, #f0e0c0): Toyozawa, Mito, Ise, Mie, Seto (5) — 15,503,379
- **Soma** (相馬, #d0c0f0): Saitama, Kochi (2) — 4,056,360
- **Nakayagikoshu** (中八木甲州, #f0d0c0): Kurosaki, Nagayama, Obama, Kagami (4) — 3,433,941
- **Sanzu** (三途, #f0c8e0): Okayama, Tosa, Naruto, Shiogami (4) — 4,192,923
- **Nankai** (南海, #d0d0d0): Nagato, Sakai, Mizuno, Uruwa, Mutsu, Aomori, Oita, Kii (8) — 4,826,714
- Sep-8 note interpretation: parentheticals = prefectures ADDED to existing regions. "Okami region" was an index artifact — DOES NOT EXIST. Mutsu + Suzuka regions dissolved 2026 (in-universe "2026 regional scheme revision").
- Contiguity verified via adjacency analysis (`maps/regions/check_contiguity.py`).

## POPULATION CANON (user directive 2026-10-08)
- **90.2M was stale**: live infobox = 89,562,228 (2026 est) / 89,608,133 (2025 census). Population DECLINE is canon.
- Prefectures table raw rows (97.0M) rescaled: 2025 col x0.923378 -> 89,608,133; 2020 col x0.935661 -> 90,757,004. Per-prefecture rescaled values: `maps/regions/rescaled_prefectures.csv`. Index populations below are the STALE 102.4M set — do not use.
- PENDING SWEEP: Prefectures of Okaiken table + 48 prefecture articles need rescaled populations + region field updates (Iwate article wrongly says Urakawa; Saitama says Mutsu; Seto/Kurosaki say Suzuka; Miyagi has no region).

"""
marker = "## "
idx = src.find(marker)
src = src[:idx] + canon_block + src[idx:] if idx > 0 else canon_block + src
open(p, "w", encoding="utf-8").write(src)
print("prefectures_index updated")
