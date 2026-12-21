"""Update the local G1 Climax 2026 main article: results through Day 11,
standings, headlines, upcoming shows, trimmed See also."""
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

P = r'B:\02_GIT CONNECTED\wiki\articles\G1 Climax 2026.mediawiki'
c = open(P, encoding='utf-8').read()

# ---- 1. Results table: add Days 6-11 after Day 5 row ----
old_tail = """| 5
| Sep 13
| A
| 3
| [[Aizawa]]
| [[G1 Climax 2026 Day 5]]
|}"""
new_tail = """| 5
| Sep 13
| A
| 3
| [[Aizawa]]
| [[G1 Climax 2026 Day 5]]
|-
| 6
| Sep 15
| B
| 3
| [[Aizawa]]
| [[G1 Climax 2026 Day 6]]
|-
| 7
| Sep 17
| A
| 4
| [[Ogasawara]]
| [[G1 Climax 2026 Day 7]]
|-
| 8
| Sep 19
| B
| 4
| [[Ogasawara]]
| [[G1 Climax 2026 Day 8]]
|-
| 9
| Sep 21
| A
| 5
| [[Naruto]]
| [[G1 Climax 2026 Day 9]]
|-
| 10
| Sep 23
| B
| 5
| [[Naruto]]
| [[G1 Climax 2026 Day 10]]
|-
| 11
| Sep 25
| A
| 6
| [[Tosa]]
| [[G1 Climax 2026 Day 11]]
|}"""
assert old_tail in c
c = c.replace(old_tail, new_tail)

# ---- 2. Standings: replace whole section ----
i = c.find('=== Current standings ===')
j = c.find('=== Tournament headlines ===')
assert i > 0 and j > i
new_standings = """=== Current standings ===

;Block A (after Day 11 — Round 6)

{| class="wikitable" style="text-align:center;"
! #
! Wrestler
! W-L-D
! Pts
|-
| 1
| [[Marcus Vance|Marcus "The Drill" Vance]]
| 5-0-1
| 11
|-
| 2
| [[Leoni Masua]] (c)
| 4-0-2
| 10
|-
| 3
| [[Kawada Masahiro]]
| 5-1-0
| 10
|-
| 4
| [[Ryohei Maeda]]
| 4-2-0
| 8
|-
| 5
| [[The Marauder]]
| 3-3-0
| 6
|-
| 6
| [[Honda Masanori]]
| 2-3-1
| 5
|-
| 7
| [[Nakamura Shinsuke]]
| 2-4-0
| 4
|-
| 8
| [[Kengo Vaiahi|Kengo]]
| 2-4-0
| 4
|-
| 9
| [[Big Stan]]
| 1-5-0
| 2
|-
| 10
| [[Katsuhiko Morita]]
| 0-6-0
| 0
|}

''Note: On September 16, [[Big Stan]] withdrew from the tournament with a [[Big Stan knee injury (2026)|torn meniscus]]. His remaining block matches (Rounds 4–9) are recorded as forfeit losses, with each opponent receiving two points. Kawada's Round 4 win and Leoni's Round 6 win are forfeit results.''

;Block B (after Day 10 — Round 5)

{| class="wikitable" style="text-align:center;"
! #
! Wrestler
! W-L-D
! Pts
|-
| 1
| [[KAZUKI (wrestler)|KAZUKI]]
| 5-0-0
| 10
|-
| 2
| [[Takagi Yuto]]
| 4-1-0
| 8
|-
| 3
| [[Taumafa Vaiahi]] (c)
| 4-1-0
| 8
|-
| 4
| [[Jusuf Muntasir]] (c)
| 3-2-0
| 6
|-
| 5
| [[Daigo Kuroki]]
| 2-3-0
| 4
|-
| 6
| [[Tadayoshi Ishida]]
| 2-3-0
| 4
|-
| 7
| [[Yuto Ono]] (c)
| 2-3-0
| 4
|-
| 8
| [[Mamadou Diallo|Mamadou "The Hammer" Diallo]]
| 2-3-0
| 4
|-
| 9
| [[Jin Tanaka|Jin "Bulldog" Tanaka]]
| 1-4-0
| 2
|-
| 10
| [[Diego Reyes|Diego "The Cobra" Reyes]]
| 0-5-0
| 0
|}

"""
c = c[:i] + new_standings + c[j:]

# ---- 3. Headlines: append Days 6-11 after Day 5 headline ----
anchor = "([[G1 Climax 2026 Day 5|Full results]]; [[Big Stan knee injury (2026)|injury article]])"
assert anchor in c
new_headlines = anchor + """
* '''Day 6 (Aizawa):''' KAZUKI def. Jusuf in 17:56 — and the truth-teller bumped for the Twin Star Press. Taumafa runs over Diallo to go 3-0. KAZUKI, Takagi, and Taumafa all stand perfect at 6 points. ([[G1 Climax 2026 Day 6|Full results]])
* '''Day 7 (Ogasawara):''' The first forfeit — Kawada collects the withdrawn Stan's points to a standing ovation. Vance pins Kengo clean in the betrayal match. Leoni def. Maeda, the dojo brothers' first G1 meeting. ([[G1 Climax 2026 Day 7|Full results]])
* '''Day 8 (Ogasawara):''' The Kuroshio reunion — KAZUKI def. Kuroki, then the bow of the brothers. Takagi, KAZUKI, and Taumafa stay perfect; the block's three undefeated men are on collision course. ([[G1 Climax 2026 Day 8|Full results]])
* '''Day 9 (Naruto):''' The draw — Leoni and Vance go 30:00, both men standing at the bell, the Spear and the Drill Driver both kicked out of. Kawada hands the Marauder his first clean pin loss. ([[G1 Climax 2026 Day 9|Full results]])
* '''Day 10 (Naruto):''' The first collision of the undefeated three — KAZUKI def. Takagi in 21:12, the Dragon's first loss. Taumafa def. Jusuf in the champions' war. KAZUKI alone atop Block B at 5-0. ([[G1 Climax 2026 Day 10|Full results]])
* '''Day 11 (Tosa):''' Maeda solves the Marauder with speed — the second answer to the block's central question. Kawada def. Kengo; three men now sit within one point in Block A. Leoni collects the Stan forfeit. ([[G1 Climax 2026 Day 11|Full results]])"""
c = c.replace(anchor, new_headlines)

# ---- 4. Upcoming shows: replace section ----
i = c.find('=== Upcoming shows ===')
j = c.find('== See also ==')
assert i > 0 and j > i
new_upcoming = """=== Upcoming shows ===

{| class="wikitable" style="text-align:center;"
! Day
! Date
! Block
! Round
! City
! Featured matches
|-
| 12
| Sun Sep 27
| B
| 6
| [[Tosa]]
| KAZUKI vs. Taumafa — the undefeated leader against the family giant; Takagi vs. Diallo; Jusuf vs. Kuroki
|-
| 13
| Tue Sep 29
| A
| 7
| [[Anjo-Saikawa]]
| '''Leoni vs. The Marauder''' — the Spear against the no-sell; Vance vs. Honda; Maeda vs. Kawada; Morita vs. Stan (forfeit)
|-
| 14
| Thu Oct 1
| B
| 7
| [[Anjo-Saikawa]]
| KAZUKI vs. Ishida; Takagi vs. Ono; Taumafa vs. Tanaka
|-
| 15
| Sat Oct 3
| A
| 8
| [[Tsuda]]
| Leoni vs. Nakamura; Vance vs. Maeda; Kawada vs. Honda
|-
| 16
| Mon Oct 5
| B
| 8
| [[Tsuda]]
| '''Takagi vs. Taumafa''' — the block's marquee collision
|-
| 17
| Wed Oct 7
| A
| 9
| [[Toyozawa]]
| '''Leoni vs. Kawada''' — the match that may decide Block A
|-
| 18
| Fri Oct 9
| B
| 9
| [[Toyozawa]]
| KAZUKI vs. Diallo; Takagi vs. Reyes; Ishida vs. Taumafa — the final block night
|-
| Final
| Sun Oct 18
| —
| —
| [[Aizawa]]
| G1 Final at the [[Aizawa Dome]] — Block A winner vs. Block B winner
|}

"""
c = c[:i] + new_upcoming + c[j:]

# ---- 5. See also: replace to end of file ----
i = c.find('== See also ==')
assert i > 0
new_seealso = """== See also ==

* [[NOPW]]
* [[G1 Climax]]
* [[G1 Climax 2026 Day 1]]
* [[G1 Climax 2026 Day 5]]
* [[G1 Climax 2026 Day 9]]
* [[G1 Climax 2026 Day 11]]
* [[Wrestling Summit]]
* [[Shendan Cup 2026]]
* [[Island Invasion Tour 2026]]
* [[Power Struggle 2026]]
* [[Leoni Masua]]
* [[Marcus Vance]]
* [[KAZUKI (wrestler)|KAZUKI]]
* [[Kawada Masahiro]]
* [[Taumafa Vaiahi]]
* [[Takagi Yuto]]
* [[Jusuf Muntasir]]
* [[The Marauder]]
* [[Big Stan knee injury (2026)]]
* [[Cannon Club]]
* [[IGO Heavyweight Championship]]
* [[Aizawa Dome]]
"""
c = c[:i] + new_seealso

open(P, 'w', encoding='utf-8').write(c)
print('Main article updated:', len(c), 'chars')
