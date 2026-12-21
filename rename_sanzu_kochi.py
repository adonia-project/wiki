# -*- coding: utf-8 -*-
"""Rename the O-1's crossing system: Seto-Suzuka -> Sanzu-Kochi Link (Carl directive 2026-11-17).
Seto & Suzuka prefectures are on the O-5 corridor; the O-1's Okayama->Kochi crossing is the Sanzu-Kochi Link."""
import io, os, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')

BASE = r'B:\02_GIT CONNECTED\wiki\articles'
EM = '\u2014'  # em dash
EN = '\u2013'  # en dash

def fix(path, pairs, must=True):
    with io.open(path, encoding='utf-8', newline='') as f:
        t = f.read()
    orig = t
    for old, new in pairs:
        if old in t:
            t = t.replace(old, new)
        elif must:
            print(f'  !! NOT FOUND in {os.path.basename(path)}: {old[:80]}')
    if t != orig:
        with io.open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(t)
        print('OK:', os.path.basename(path))
    else:
        print('no change:', os.path.basename(path))

E = BASE + r'\Countries\Okaiken\Infrastructure\expressways'
I = BASE + r'\Countries\Okaiken\Infrastructure'

# 1. O-1
fix(E + r'\O-1_Expressway.mediawiki', [
    ("the '''Seto-Suzuka crossing''' followed: a 19.36-kilometre system pairing six kilometres of '''[[Great Seto-Suzuka Bridge]]''' suspension and cable-stayed spans",
     "the '''Sanzu-Kochi Link''' followed: a 19.36-kilometre system pairing six kilometres of '''Sanzu-Kochi Link Bridge''' suspension and cable-stayed spans"),
    ("with the 12.99-kilometre '''Seto-Suzuka West Portal Tunnel''' (whose 12.26-kilometre main drive remains the longest road tunnel in the archipelago), linking the Seto-Suzuka West Portal in Okayama Prefecture to the East Portal in Kochi Prefecture",
     "with the 12.99-kilometre '''Sanzu-Kochi Link Tunnel''' (whose 12.26-kilometre main drive remains the longest road tunnel in the archipelago), linking the Sanzu-Kochi West Portal in Okayama Prefecture to the East Portal in Kochi Prefecture"),
    ("[[Seto-Suzuka West Portal]]", "[[Sanzu-Kochi West Portal]]"),
    ("[[Seto-Suzuka East Portal]]", "[[Sanzu-Kochi East Portal]]"),
    ("Harujima-Naruto and Seto-Suzuka crossing sections", "Harujima-Naruto and Sanzu-Kochi Link sections"),
])

# 2. Hub
fix(I + r'\Expressways in Okaiken.mediawiki', [
    ("The '''Seto-Suzuka crossing''', the 19.36-kilometer system on the O-1 pairing six kilometers of [[Great Seto-Suzuka Bridge]] suspension and cable-stayed spans",
     "The '''Sanzu-Kochi Link''', the 19.36-kilometer system on the O-1 pairing six kilometers of [[Sanzu-Kochi Link Bridge]] suspension and cable-stayed spans"),
    ("with the 12.99-kilometer Seto-Suzuka West Portal Tunnel between the West Portal in Okayama Prefecture and the East Portal in Kochi Prefecture",
     "with the 12.99-kilometer Sanzu-Kochi Link Tunnel between the Sanzu-Kochi West Portal in Okayama Prefecture and the East Portal in Kochi Prefecture"),
    ("[[Suzuka Kaikyo Bridge]], [[Great Seto-Suzuka Bridge]]", "[[Suzuka Kaikyo Bridge]], [[Sanzu-Kochi Link Bridge]]"),
    ("* [[Great Seto-Suzuka Bridge]]", "* [[Sanzu-Kochi Link Bridge]]"),
])

# 3. Jidosha
fix(I + r'\Okaiken Jidosha.mediawiki', [
    ("* '''Seto-Suzuka crossing''' (1988): The 19.36-kilometer system on the O-1 pairing six kilometers of [[Great Seto-Suzuka Bridge]] suspension and cable-stayed spans",
     "* '''Sanzu-Kochi Link''' (1988): The 19.36-kilometer system on the O-1 pairing six kilometers of [[Sanzu-Kochi Link Bridge]] suspension and cable-stayed spans"),
    ("with the 12.99-kilometer Seto-Suzuka West Portal Tunnel, whose 12.26-kilometer main drive remains the longest road tunnel in the archipelago. Opened in April 1988 between the Seto-Suzuka West Portal in Okayama Prefecture (Sanzu) and the East Portal in Kochi Prefecture (Yagikoshu)",
     "with the 12.99-kilometer Sanzu-Kochi Link Tunnel, whose 12.26-kilometer main drive remains the longest road tunnel in the archipelago. Opened in April 1988 between the Sanzu-Kochi West Portal in Okayama Prefecture (Sanzu) and the East Portal in Kochi Prefecture (Yagikoshu)"),
    ("[[Suzuka Kaikyo Bridge]], [[Great Seto-Suzuka Bridge]]", "[[Suzuka Kaikyo Bridge]], [[Sanzu-Kochi Link Bridge]]"),
    ("* [[Great Seto-Suzuka Bridge]]", "* [[Sanzu-Kochi Link Bridge]]"),
])

# 4. Template navbox
fix(I + r'\Template_Expressways_of_Okaiken.mediawiki', [
    ("* [[Great Seto-Suzuka Bridge]]", "* [[Sanzu-Kochi Link Bridge]]"),
])

# 5. Transport in Okaiken
fix(I + r'\Transport in Okaiken.mediawiki', [
    ("The '''Seto-Suzuka crossing''' (April 1988) " + EM + " the [[Great Seto-Suzuka Bridge]] spans co-located with the [[Harujima Shinkansen]], joined to the 12.99-kilometer Seto-Suzuka West Portal Tunnel, the longest road tunnel in the archipelago " + EM + " completed",
     "The '''Sanzu-Kochi Link''' (April 1988) " + EM + " the [[Sanzu-Kochi Link Bridge]] spans co-located with the [[Harujima Shinkansen]], joined to the 12.99-kilometer Sanzu-Kochi Link Tunnel, the longest road tunnel in the archipelago " + EM + " completed"),
])

# 6. O-51
fix(E + r'\O-51_Expressway.mediawiki', [
    ("the O-1's Seto-Suzuka crossing to the north", "the O-1's Sanzu-Kochi Link to the north"),
])

# 7. O-5
fix(E + r'\O-5_Expressway.mediawiki', [
    ("the O-1's 1985 Naruto and 1988 Seto-Suzuka crossings", "the O-1's 1985 Naruto and 1988 Sanzu-Kochi Link crossings"),
])

# 8. O-32 (Tajima is on the O-5's Suzuka Kaikyo crossing, opened 1991)
fix(E + r'\O-32_Expressway.mediawiki', [
    ("born as a by-product of the 1988 Great Seto-Suzuka Bridge: the Tajima terminal of the Harujima Shinkansen",
     "born as a by-product of the O-5's 1991 Suzuka Kaikyo crossing: the Tajima terminal of the Harujima Shinkansen"),
])

# 9. M-26 (Ishijima's fixed link = O-5's Suzuka Kaikyo crossing, 1991)
fix(E + r'\M-26_Expressway.mediawiki', [
    ("The port access route was a direct child of the 1988 island link openings: once the Great Seto-Suzuka Bridge gave Ishijima a fixed grade-separated tie to the national grid, the Public Corporation's port-area plan of 1990",
     "The port access route was a direct child of the island link openings: once the O-5's Suzuka Kaikyo crossing gave Ishijima a fixed grade-separated tie to the national grid in 1991, the Public Corporation's port-area plan of 1992"),
])

# 10. Okaiken flagship (maritime section)
fix(BASE + r'\Countries\Okaiken\Okaiken.mediawiki', [
    ("the [[Great Seto-Suzuka Bridge]] (1988)", "the [[Sanzu-Kochi Link Bridge]] (1988)"),
])

# 11. Sync stale duplicate copies of Transport in Okaiken with the corrected Infrastructure copy
src = I + r'\Transport in Okaiken.mediawiki'
for dst in [BASE + r'\Transport_in_Okaiken.mediawiki', BASE + r'\Countries\Okaiken\Transport in Okaiken.mediawiki']:
    if os.path.exists(dst):
        shutil.copyfile(src, dst)
        print('synced stale copy:', os.path.basename(os.path.dirname(dst)), '\\', os.path.basename(dst))

print('\nDone.')
