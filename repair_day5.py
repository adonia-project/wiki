"""Repair mojibake in Day 5 article with error-tolerant round-trip.
The file was read as cp1252 and re-saved as UTF-8 (double-encoded), but at least one
byte (0x97) was already mojibake from an earlier pass. Use errors='replace' style
handling: encode cp1252 with a safe fallback, decode utf-8 leniently, then manually
fix any leftovers."""
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

p = r'B:\02_GIT CONNECTED\wiki\articles\G1 Climax 2026 Day 5.mediawiki'
c = open(p, encoding='utf-8-sig').read()

# Round-trip: cp1252 encode (unmappable chars -> keep as latin-1 fallback), utf-8 decode
raw = c.encode('cp1252', errors='replace')
fixed = raw.decode('utf-8', errors='replace')

# 0x97 in cp1252 is an em dash; if it survived as replacement char, map it
fixed = fixed.replace('\ufffd', '\u2014')

assert '\u00e2\u20ac\u201d' not in fixed
print('em dashes:', fixed.count('\u2014'))
open(p, 'w', encoding='utf-8').write(fixed)
print('repaired, length', len(fixed))
for l in fixed.split('\n'):
    if 'remaining schedule' in l:
        print(l[:170])
