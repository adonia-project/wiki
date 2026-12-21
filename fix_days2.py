"""Day 10 + Day 11 fixes only (Days 8-9 already applied)."""
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

BASE = r'B:\02_GIT CONNECTED\wiki\articles'

def fix(fname, replacements):
    p = BASE + '\\' + fname
    c = open(p, encoding='utf-8').read()
    for old, new in replacements:
        assert old in c, f'{fname}: NOT FOUND: {old[:70]!r}'
        c = c.replace(old, new)
    open(p, 'w', encoding='utf-8').write(c)
    print(f'{fname}: {len(replacements)} fixes applied')

fix('G1 Climax 2026 Day 10.mediawiki', [
    ("""| 2
| {{face}} [[Diego Reyes|Diego "The Cobra" Reyes]]
| {{face}} [[Yuto Ono]] (c)
| Reyes wins — Cobra Twist
| 11:08""",
     """| 2
| {{face}} [[Yuto Ono]] (c)
| {{heel}} [[Jin Tanaka|Jin "Bulldog" Tanaka]]
| Ono wins — Ono Driver
| 11:08"""),
    ("""| 3
| {{face}} [[Tadayoshi Ishida]]
| {{heel}} [[Jin Tanaka|Jin "Bulldog" Tanaka]]
| Ishida wins — Ishida Lock
| 9:44""",
     """| 3
| {{face}} [[Tadayoshi Ishida]]
| {{face}} [[Diego Reyes|Diego "The Cobra" Reyes]]
| Ishida wins — Ishida Lock
| 9:44"""),
    ("""* '''Match 2: Reyes def. Ono.''' The Cobra's first points — finally. Ono, the young lion, fought with the belief that made the crowd adopt him; Reyes, 0-4 and desperate, fought with the pride of a tag champion on a losing tour. The Cobra Twist at 11:08 ended it. Reyes is 1-4; Ono falls to 1-4, and the two men embraced after the bell — the tag champion and the young lion, both rebuilding. '''Crowd:''' '''REYES''' chants — the crowd wanted the Cobra's first win. POP for the Twist, warm applause for both.""",
     """* '''Match 2: Ono def. Tanaka.''' The young lion against the Bulldog. Ono, 1-3 and reeling, fought with the belief that made the crowd adopt him; Tanaka, 1-3, brawled like a man with nothing to lose. The Ono Driver at 11:08 ended it. Ono is 2-3; Tanaka falls to 1-4, and the Bulldog's G1 is a lonely tour. '''Crowd:''' '''ONO''' chants — the building adopted the youngest man in the field weeks ago. POP for the Ono Driver."""),
    ("""* '''Match 3: Ishida def. Tanaka.''' The veteran's third straight win since the Jusuf humiliation — and it came against the Bulldog, the man who walked out on the Cannon Club's last stand. Tanaka brawled; Ishida wrestled. The Ishida Lock at 9:44, center of the ring, ended it. Ishida is 3-2; Tanaka falls to 1-4. '''Crowd:''' '''ISHIDA''' chants. The rebound story is the block's quiet feel-good run.""",
     """* '''Match 3: Ishida def. Reyes.''' The veteran against the winless Cobra. Reyes, 0-4, threw everything — the Cobra Twist nearly turned it at the eight-minute mark — and Ishida, whose G1 has been a quiet rebuilding since the 8:56 humiliation, answered with the mat game. The Ishida Lock at 9:44, center of the ring, ended it. Ishida is 2-3; Reyes falls to 0-5, and the tag champion's singles tour is a losing one. '''Crowd:''' '''ISHIDA''' chants. Sympathetic applause for Reyes."""),
    ("""| 5
| {{face}} [[Tadayoshi Ishida]]
| 3-2-0
| 6
|-
| 6
| {{face}} [[Daigo Kuroki]]
| 2-3-0
| 4
|-
| 7
| {{face}} [[Diego Reyes|Diego "The Cobra" Reyes]]
| 1-4-0
| 2
|-
| 8
| {{face}} [[Yuto Ono]] (c)
| 1-4-0
| 2
|-
| 9
| {{heel}} [[Jin Tanaka|Jin "Bulldog" Tanaka]]
| 1-4-0
| 2
|-
| 10
| {{heel}} [[Mamadou Diallo|Mamadou "The Hammer" Diallo]]
| 1-4-0
| 2""",
     """| 5
| {{face}} [[Daigo Kuroki]]
| 2-3-0
| 4
|-
| 6
| {{face}} [[Tadayoshi Ishida]]
| 2-3-0
| 4
|-
| 7
| {{face}} [[Yuto Ono]] (c)
| 2-3-0
| 4
|-
| 8
| {{heel}} [[Mamadou Diallo|Mamadou "The Hammer" Diallo]]
| 2-3-0
| 4
|-
| 9
| {{heel}} [[Jin Tanaka|Jin "Bulldog" Tanaka]]
| 1-4-0
| 2
|-
| 10
| {{face}} [[Diego Reyes|Diego "The Cobra" Reyes]]
| 0-5-0
| 0"""),
    ("""* '''Ishida's rebound is real.''' Three straight since the 8:56 humiliation: Diallo, Reyes, Tanaka. The veteran is 3-2 with a run the press is calling the quiet story of Block B.""",
     """* '''The middle is tightening.''' Kuroki, Ishida, Ono, and Diallo all sit at 4 points — the block's middle tier is stacked, and the rounds ahead will sort the chasers from the passed."""),
])

fix('G1 Climax 2026 Day 11.mediawiki', [
    ("""| 6
| {{tweener}} [[Nakamura Shinsuke]]
| 3-4-0
| 6
|-
| 7
| {{face}} [[Honda Masanori]]
| 2-3-1
| 5
|-
| 8
| {{heel}} [[Kengo Vaiahi|Kengo]]
| 2-4-0
| 4""",
     """| 6
| {{face}} [[Honda Masanori]]
| 2-3-1
| 5
|-
| 7
| {{heel}} [[Kengo Vaiahi|Kengo]]
| 2-4-0
| 4
|-
| 8
| {{tweener}} [[Nakamura Shinsuke]]
| 2-4-0
| 4"""),
    ("Nakamura falls to 3-4.", "Nakamura falls to 2-4."),
])

print('Day 10 and Day 11 fixes applied.')
