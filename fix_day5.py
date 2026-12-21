"""Fix Marauder remaining-schedule error in Day 5 article (mojibake-safe)."""
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

p = r'B:\02_GIT CONNECTED\wiki\articles\G1 Climax 2026 Day 5.mediawiki'
c = open(p, encoding='utf-8').read()

# The file contains mojibake for the em dash (UTF-8 bytes read as cp1252 earlier).
# Match on the stable prefix/suffix instead of the dash.
prefix = "The Marauder's remaining schedule: Kawada (Round 4), Leoni (Round 7, Anjo-Saikawa"
suffix = " the Spear kickout match), Stan (Round 8, Tsuda), Nakamura (Round 9)."

i = c.find(prefix)
assert i != -1, 'prefix not found'
j = c.find(suffix, i)
assert j != -1, 'suffix not found'

em = '\u2014'
new = ("The Marauder's remaining schedule: Morita (Round 4, Ogasawara), "
       "Kawada (Round 5, Naruto), "
       "Leoni (Round 7, Anjo-Saikawa " + em + " the Spear kickout match), "
       "Stan (Round 8, Tsuda " + em + " forfeit), Nakamura (Round 9).")

c = c[:i] + new + c[j + len(suffix):]
open(p, 'w', encoding='utf-8').write(c)
print('Day 5 Marauder schedule fixed')
