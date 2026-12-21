"""Replace the standings tables in the main G1 article with round-robin crosstables.
Cell = row wrestler's result vs column opponent: W/L/D, F = forfeit win, f = forfeit loss,
blank = not yet held, diagonal = em dash."""
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

P = r'B:\02_GIT CONNECTED\wiki\articles\G1 Climax 2026.mediawiki'
c = open(P, encoding='utf-8').read()

# ---- all published results, as (winner, loser) or (a, b, 'D') or (winner, loser, 'F'/'f') ----
# Block A, Rounds 1-6
A = [
    # R1
    ('Leoni', 'Morita'), ('Vance', 'Marauder'), ('Kengo', 'Maeda'),
    ('Kawada', 'Nakamura'), ('Stan', 'Honda'),
    # R2
    ('Kawada', 'Morita'), ('Marauder', 'Kengo'), ('Maeda', 'Nakamura'),
    ('Vance', 'Stan'), ('Leoni', 'Honda', 'D'),
    # R3
    ('Maeda', 'Morita'), ('Marauder', 'Honda'), ('Nakamura', 'Stan'),
    ('Vance', 'Kawada'), ('Leoni', 'Kengo'),
    # R4
    ('Honda', 'Nakamura'), ('Marauder', 'Morita'), ('Kawada', 'Stan', 'F'),
    ('Vance', 'Kengo'), ('Leoni', 'Maeda'),
    # R5
    ('Maeda', 'Honda'), ('Nakamura', 'Morita'), ('Kawada', 'Marauder'),
    ('Kengo', 'Stan', 'F'), ('Leoni', 'Vance', 'D'),
    # R6
    ('Honda', 'Morita'), ('Leoni', 'Stan', 'F'), ('Kawada', 'Kengo'),
    ('Vance', 'Nakamura'), ('Maeda', 'Marauder'),
]
# Block B, Rounds 1-5
B = [
    # R1
    ('KAZUKI', 'Tanaka'), ('Jusuf', 'Ishida'), ('Taumafa', 'Ono'),
    ('Takagi', 'Kuroki'), ('Diallo', 'Reyes'),
    # R2
    ('Tanaka', 'Reyes'), ('Ishida', 'Diallo'), ('Taumafa', 'Kuroki'),
    ('KAZUKI', 'Ono'), ('Takagi', 'Jusuf'),
    # R3
    ('Kuroki', 'Ishida'), ('Ono', 'Reyes'), ('Takagi', 'Tanaka'),
    ('Taumafa', 'Diallo'), ('KAZUKI', 'Jusuf'),
    # R4
    ('Diallo', 'Tanaka'), ('Takagi', 'Ishida'), ('Jusuf', 'Ono'),
    ('Taumafa', 'Reyes'), ('KAZUKI', 'Kuroki'),
    # R5
    ('Kuroki', 'Diallo'), ('Ono', 'Tanaka'), ('Ishida', 'Reyes'),
    ('Jusuf', 'Taumafa'), ('KAZUKI', 'Takagi'),
]

A_order = ['Vance', 'Leoni', 'Kawada', 'Maeda', 'Marauder', 'Honda',
           'Nakamura', 'Kengo', 'Stan', 'Morita']
B_order = ['KAZUKI', 'Takagi', 'Taumafa', 'Jusuf', 'Kuroki', 'Ishida',
           'Ono', 'Diallo', 'Tanaka', 'Reyes']

A_links = {
    'Vance': '[[Marcus Vance|Vance]]', 'Leoni': '[[Leoni Masua|Leoni]]',
    'Kawada': '[[Kawada Masahiro|Kawada]]', 'Maeda': '[[Ryohei Maeda|Maeda]]',
    'Marauder': '[[The Marauder|Marauder]]', 'Honda': '[[Honda Masanori|Honda]]',
    'Nakamura': '[[Nakamura Shinsuke|Nakamura]]', 'Kengo': '[[Kengo Vaiahi|Kengo]]',
    'Stan': '[[Big Stan|Stan]]', 'Morita': '[[Katsuhiko Morita|Morita]]',
}
B_links = {
    'KAZUKI': '[[KAZUKI (wrestler)|KAZUKI]]', 'Takagi': '[[Takagi Yuto|Takagi]]',
    'Taumafa': '[[Taumafa Vaiahi|Taumafa]]', 'Jusuf': '[[Jusuf Muntasir|Jusuf]]',
    'Kuroki': '[[Daigo Kuroki|Kuroki]]', 'Ishida': '[[Tadayoshi Ishida|Ishida]]',
    'Ono': '[[Yuto Ono|Ono]]', 'Diallo': '[[Mamadou Diallo|Diallo]]',
    'Tanaka': '[[Jin Tanaka|Tanaka]]', 'Reyes': '[[Diego Reyes|Reyes]]',
}

def build(results, order, links):
    # cell[a][b] = result symbol from a's perspective
    cell = {a: {b: '' for b in order} for a in order}
    for r in results:
        if len(r) == 3 and r[2] == 'D':
            a, b = r[0], r[1]
            cell[a][b] = 'D'; cell[b][a] = 'D'
        elif len(r) == 3 and r[2] == 'F':   # forfeit: winner F, loser f
            w, l = r[0], r[1]
            cell[w][l] = 'F'; cell[l][w] = 'f'
        else:
            w, l = r[0], r[1]
            cell[w][l] = 'W'; cell[l][w] = 'L'
    lines = ['{| class="wikitable" style="text-align:center; font-size:90%;"',
             '! Wrestler']
    for b in order:
        lines.append('! ' + b)
    lines.append('! W-L-D')
    lines.append('! Pts')
    for a in order:
        w = sum(1 for b in order if cell[a][b] in ('W', 'F'))
        d = sum(1 for b in order if cell[a][b] == 'D')
        l = sum(1 for b in order if cell[a][b] in ('L', 'f'))
        pts = 2 * w + d
        lines.append('|-')
        lines.append('| ' + links[a])
        for b in order:
            lines.append('| ' + ('—' if a == b else cell[a][b]))
        lines.append('| %d-%d-%d' % (w, l, d))
        lines.append('| ' + str(pts))
    lines.append('|}')
    return '\n'.join(lines)

legend = """''Cell shows the row wrestler's result against the column opponent: '''W''' win · '''L''' loss · '''D''' draw · '''F''' forfeit win · '''f''' forfeit loss · blank = match not yet held. Big Stan's forfeits per the [[Big Stan knee injury (2026)|September 16 withdrawal]].''"""

tableA = build(A, A_order, A_links)
tableB = build(B, B_order, B_links)

# Replace Block A standings table
i = c.find(';Block A (after Day 11')
j = c.find(';Block B (after Day 10')
assert i > 0 and j > i
c = c[:i] + ';Block A (after Day 11 — Round 6)\n\n' + tableA + '\n\n' + legend + '\n\n' + c[j:]

# Replace Block B standings table (through end of section, up to next ===)
i = c.find(';Block B (after Day 10')
j = c.find('=== Tournament headlines ===')
assert i > 0 and j > i
c = c[:i] + ';Block B (after Day 10 — Round 5)\n\n' + tableB + '\n\n' + legend + '\n\n' + c[j:]

open(P, 'w', encoding='utf-8').write(c)
print('Crosstables written. Article length:', len(c))
