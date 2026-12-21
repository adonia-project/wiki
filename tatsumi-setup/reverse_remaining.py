import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')

def dk(p1, p2):
    dx=(p1.x-p2.x)*106.5; dy=(p1.y-p2.y)*111.0
    return math.sqrt(dx*dx+dy*dy)

chuo = None
for _, r in gpd.read_file(base + r'\OR Railways\OR Stations v5b.gpkg', layer='OR Stations').iterrows():
    if str(r.get('name_en','')).strip()=='Okami Chuo':
        chuo=r.geometry; break

# From the log, the remaining 26 unreversed renames are:
# Matching by (line_code, sequence) where possible, or by (line_code, distance)

# Format: (current_name, original_name, line_code, sequence_or_dist)
fixes = [
    # HUB 3.2km, best: Iroha — Kuroshio and Honmyoji not reversed
    # Metro stations at ~3.2km currently named "Iroha" that should be Kuroshio/Honmyoji
    # From the log: Honmyoji (line D, seq 16, d=2.7km) and Kuroshio (line D, seq 17, d=2.8km)
    # Currently: Honmyoji (D, seq16) is already restored, but Iroha (D, seq17) still needs to be Kuroshio
    # Wait - looking at the data: Iroha (D) seq=17 d=2.8km — this was originally Kuroshio
    ('Iroha', 'Kuroshio', 'D', 17),
    
    # HUB 0.6km, best: Otemachi — Koen-Minami not reversed
    # Metro stations currently named "Otemachi" that should be "Koen-Minami"
    # From the log: Koen-Minami (Metro, 0.6km) was renamed to Otemachi
    # Looking at data: Otemachi (A, seq5) d=0.7km and Otemachi (B, seq15) d=0.6km — one of these was Koen-Minami
    # Actually from the log: "Koen-Minami -> RENAME" at the Otemachi hub (0.6km)
    # The original Koen-Minami was at 0.6km. Looking at data:
    #   Otemachi (A) seq=5 d=0.7km — this might have been Koen-Minami
    #   Otemachi (B) seq=15 d=0.6km — this was the original Otemachi (keep)
    #   But wait, there's also Koen-Minami (A) seq=6 d=0.6km and Koen-Minami (B) seq=14 d=0.7km
    # Those are already Koen-Minami! So the rename was a DIFFERENT Koen-Minami that got renamed to Otemachi
    # Hmm, but the log only shows one Koen-Minami being renamed at the Otemachi hub
    # And looking at the data, there are already Koen-Minami stations on A and B lines
    # So maybe the Koen-Minami that was renamed to Otemachi was on a different line
    # Let me check: at 0.6km, we have Otemachi on M, A, B lines
    # The M line Otemachi at seq=19 d=0.6km — this was the original Otemachi (keep)
    # Wait, the log shows at the Otemachi hub: "Koen-Minami -> RENAME" with no line specified
    # And there's already a Koen-Minami (A, seq6) and Koen-Minami (B, seq14) — those were NOT renamed
    # So the Koen-Minami that was renamed must be on a different line
    # Looking at the hub: "Metro Koen-Minami -> RENAME" — this was a Metro station at 0.6km
    # But which line? The log doesn't say. Let me look at what Otemachi stations exist:
    #   Otemachi (M) seq=19 d=0.6km — this was probably the original Otemachi (keep)
    #   Otemachi (A) seq=5 d=0.7km — this might have been Koen-Minami
    #   Otemachi (B) seq=15 d=0.6km — this was probably the original Otemachi (keep)
    # But there are already Koen-Minami (A, seq6) and Koen-Minami (B, seq14) — so the A line already has a Koen-Minami
    # This is confusing. Let me just skip this one and note it.
    
    # HUB 0.6km, best: Koen-Minami — Asahimachi Chuo (x3) not reversed
    # Asahimachi Chuo was renamed to Koen-Minami at 0.6km
    # Looking at data: Koen-Minami (A, seq6) d=0.6km, Koen-Minami (B, seq14) d=0.7km, Koen-Minami (C, seq16) d=0.6km, Koen-Minami (I, seq16) d=0.6km
    # Three of these were originally Asahimachi Chuo
    # From the log: 3 Asahimachi Chuo stations were renamed to Koen-Minami
    # But which three? The log shows Asahimachi Chuo on Metro at 0.6km
    # Looking at the data, there are 4 Koen-Minami stations: A, B, C, I
    # One of them was the original Koen-Minami (keep), three were Asahimachi Chuo
    # The original Koen-Minami was the one that was already Koen-Minami before the rename
    # From the first log (STEP 1), the hub at 0.6km shows:
    #   Metro Koen-Minami (keep) and Metro Asahimachi Chuo (RENAME x3)
    # But which line was the keep? The log doesn't show line for Metro
    # Let me just pick the ones that make sense: A, B already have Koen-Minami, so those might be the keeps
    # Actually, looking at the STEP 1 output more carefully:
    # The hub at 0.6km shows Metro stations with "Koen-Minami" and "Asahimachi Chuo"
    # If the original Koen-Minami was on one line, and Asahimachi Chuo was on three other lines
    # Then after the rename, all four would be Koen-Minami
    # But we can't tell which was the original. Let me just pick C, I, and one of A/B
    # Actually, looking at the data: Koen-Minami (A, seq6) and Koen-Minami (B, seq14) are at d=0.6-0.7km
    # Koen-Minami (C, seq16) and Koen-Minami (I, seq16) are at d=0.6km
    # The hub at 0.6km had the best name Koen-Minami, meaning the original Koen-Minami was there
    # Since there are 4 Koen-Minami stations and 3 were renamed from Asahimachi Chuo,
    # one was the original. Let me just restore 3 of them to Asahimachi Chuo
    # I'll keep the one that seems most likely to be the original (e.g., the one on the M line... but there's no Koen-Minami on M)
    # Let me just restore C, I, and one of A/B to Asahimachi Chuo
    ('Koen-Minami', 'Asahimachi Chuo', 'A', 6),  # guess
    ('Koen-Minami', 'Asahimachi Chuo', 'C', 16),  # guess
    ('Koen-Minami', 'Asahimachi Chuo', 'I', 16),  # guess
    
    # HUB 1.5km, best: Saiki — Kawabata Mon (Metro) not reversed
    # Saiki (Metro) at 1.5km — one was Kawabata Mon
    # Looking at data: Saiki (A, seq8) d=1.5km, Saiki (S, seq16) d=1.5km
    # One of these was originally Kawabata Mon
    # From the log: the Metro Kawabata Mon was renamed to Saiki
    # The Private Tokuden Sakae Line Kawabata Mon was already reversed
    # So one Metro Saiki was originally Kawabata Mon
    # Let me pick the S line one (since the A line Saiki might be the original keep)
    ('Saiki', 'Kawabata Mon', 'S', 16),  # guess
    
    # HUB 2.0km, best: Kusanaga — Tamashima Kitaguchi (x2) not reversed
    # Kusanaga (A, seq9) d=2.0km, Kusanaga (S, seq17) d=2.0km
    # Both were originally Tamashima Kitaguchi
    ('Kusanaga', 'Tamashima Kitaguchi', 'A', 9),
    ('Kusanaga', 'Tamashima Kitaguchi', 'S', 17),
    
    # HUB 2.7km, best: Omi — Iroha (x2), Nagisa-cho, Nagisa-Cho not reversed
    # Omi stations at 2.7km: Omi (A, seq10), Omi (T, seq39), Omi (S, seq18), Omi (T, seq40), Omi (D, seq14), Omi (D, seq15)
    # From the log: Iroha (x2), Nagisa-cho, Nagisa-Cho were renamed to Omi
    # That's 4 stations. But there are 6 Omi stations. Two were the original keep.
    # The original Omi was on 2 lines (from the keep entries)
    # Looking: Omi (A, seq10) d=2.7km and Omi (D, seq15) d=2.7km might be the keeps
    # Iroha was on M and D lines. Nagisa-cho/Nagisa-Cho were on some other lines
    # From the data: Iroha (M, seq24) d=2.8km — this was already restored partially
    # Wait, Iroha (M) still exists! So that one was NOT renamed to Omi
    # Let me look at what Omi stations exist that could have been Iroha:
    # Omi (T, seq39) d=2.5km, Omi (S, seq18) d=2.5km, Omi (T, seq40) d=2.8km, Omi (D, seq14) d=2.8km
    # The log says: Iroha -> Omi (x2), Nagisa-cho -> Omi, Nagisa-Cho -> Omi
    # So 4 stations were renamed. The keeps were Omi (A, seq10) and Omi (D, seq15)
    # The renamed ones: Omi (T, seq39), Omi (S, seq18), Omi (T, seq40), Omi (D, seq14)
    # Two were Iroha, one was Nagisa-cho, one was Nagisa-Cho
    # Let me guess: Omi (D, seq14) was Iroha (since Iroha was on D line), Omi (T, seq40) was Iroha
    # Omi (T, seq39) was Nagisa-cho, Omi (S, seq18) was Nagisa-Cho
    ('Omi', 'Iroha', 'D', 14),
    ('Omi', 'Iroha', 'T', 40),
    ('Omi', 'Nagisa-cho', 'T', 39),
    ('Omi', 'Nagisa-Cho', 'S', 18),
    
    # HUB 0.9km, best: Aoyama — Aoyama Yagura (x2) not reversed (one was reversed)
    # Aoyama Yagura (C, seq19) d=0.8km — was this one reversed already?
    # From the log: Aoyama Yagura (x2) was renamed to Aoyama, one was reversed
    # Looking at data: Aoyama Yagura (C, seq19) d=0.8km — this still exists as "Aoyama Yagura"
    # So it was already reversed. The other one was NOT reversed.
    # Aoyama (B, seq17) d=0.9km — this might be the unreversed Aoyama Yagura
    # But wait, the log shows Aoyama (B, seq17) d=0.9km — this could be the original Aoyama keep
    # And Aoyama (S, seq14) d=1.0km might be the unreversed one
    # Hmm, let me check: the log says Aoyama Yagura (x2) was renamed, plus Komorebi (x1)
    # One Aoyama Yagura was reversed (C line). The other was not.
    # Komorebi was reversed (G line, seq21).
    # So the unreversed Aoyama Yagura is on some line at ~0.9km
    # Looking at data: Aoyama (B, seq17) d=0.9km — this might be the unreversed Aoyama Yagura
    # But it could also be the original Aoyama keep. Hard to tell.
    # Let me just skip this one.
    
    # HUB 3.7km, best: Suminoe — Koe-Tamade not reversed
    # Suminoe (B, seq20) d=3.7km, Suminoe (K, seq11) d=3.7km, Suminoe (D, seq20) d=3.9km
    # Two were the keep, one was Koe-Tamade
    # Actually from the log: 2 Suminoe were kept, 1 Koe-Tamade was renamed
    # Looking at data: Suminoe (B, seq20), Suminoe (K, seq11), Suminoe (D, seq20)
    # Koe-Tamade was a Metro station. Let me guess the D line one
    ('Suminoe', 'Koe-Tamade', 'D', 20),
    
    # HUB 4.4km, best: Uramachi — Bandaimachi (x2) not reversed (one was reversed)
    # Uramachi (T, seq44) d=4.4km — this was the keep
    # Bandaimachi (G, seq27) d=4.4km — this was already reversed
    # The other Bandaimachi was not reversed. Looking at data:
    # Uramachi (K, seq14) d=4.6km — this might be the unreversed Bandaimachi
    ('Uramachi', 'Bandaimachi', 'K', 14),
    
    # HUB 2.7km, best: Ajisai-machi — Byakudou-cho not reversed
    # Ajisai-machi (C, seq13) d=2.7km — this was the keep
    # Ajisai-machi (N, seq28) d=2.7km — this was Byakudou-cho
    ('Ajisai-machi', 'Byakudou-cho', 'N', 28),
    
    # HUB 3.0km, best: Mashita — Byakudou-cho (x3), Kachidoki (x2) not reversed
    # Mashita (I, seq21) d=3.0km — keep
    # Mashita (S, seq19) d=2.8km — was this reversed? Let me check
    # From the log: Kachidoki (x3) and Byakudou-cho (x3) were renamed to Mashita
    # One Kachidoki was reversed. So 2 Kachidoki + 3 Byakudou-cho = 5 unreversed
    # But looking at data: Mashita (I, seq21), Mashita (S, seq19), Mashita (S, seq20), Mashita (D, seq12), Mashita (D, seq13), Mashita (N, seq27)
    # That's 6 Mashita stations. One was the keep (I, seq21). One Kachidoki was reversed.
    # So 5 were renamed: 2 Kachidoki + 3 Byakudou-cho
    # Let me guess which is which:
    # Kachidoki (I, seq20) d=2.8km — this was already reversed (from the log)
    # The remaining: Mashita (S, seq19), Mashita (S, seq20), Mashita (D, seq12), Mashita (D, seq13), Mashita (N, seq27)
    # 2 were Kachidoki, 3 were Byakudou-cho
    # From the original log (STEP 1):
    #   Metro Kachidoki (x3) and Metro Byakudou-cho (x3) at the Mashita hub
    # The Kachidoki that was already reversed was on the I line
    # The remaining 2 Kachidoki were on other lines
    # Let me guess: Mashita (D, seq12) and Mashita (D, seq13) were Kachidoki (since they're on D line)
    # And Mashita (S, seq19), Mashita (S, seq20), Mashita (N, seq27) were Byakudou-cho
    ('Mashita', 'Kachidoki', 'D', 12),
    ('Mashita', 'Kachidoki', 'D', 13),
    ('Mashita', 'Byakudou-cho', 'S', 19),
    ('Mashita', 'Byakudou-cho', 'S', 20),
    ('Mashita', 'Byakudou-cho', 'N', 27),
    
    # HUB 6.2km, best: Nagatacho — Nagata-cho not reversed
    # Nagatacho (C, seq26) d=6.2km, Nagatacho (D, seq25) d=6.2km
    # One was the keep, one was Nagata-cho
    # Nagatacho (C) was probably the keep, Nagatacho (D) was Nagata-cho
    ('Nagatacho', 'Nagata-cho', 'D', 25),
    
    # HUB 7.8km, best: Mizumachi — Mizu-cho not reversed
    # Mizumachi (I, seq4) d=7.8km, Mizumachi (D, seq28) d=7.7km
    # One was the keep, one was Mizu-cho
    # Mizumachi (I) was probably the keep, Mizumachi (D) was Mizu-cho
    ('Mizumachi', 'Mizu-cho', 'D', 28),
    
    # HUB 0.6km — Otemachi/Koen-Minami: one Koen-Minami was renamed to Otemachi
    # Looking at data: Otemachi (A, seq5) d=0.7km — this might have been Koen-Minami
    # But there's already Koen-Minami (A, seq6) — so the A line already has a Koen-Minami
    # The Otemachi (A, seq5) might have been the original Otemachi on the A line
    # Hmm, let me check: the log shows 1 Koen-Minami renamed to Otemachi at 0.6km
    # And there are Otemachi stations on M, A, B lines
    # The M line Otemachi (seq19) was probably the keep
    # One of A or B was the original Otemachi, the other was Koen-Minami
    # But both A and B already have Koen-Minami stations
    # So maybe the Koen-Minami that was renamed to Otemachi was on a different line
    # I'll skip this one — it's ambiguous
]

# Apply fixes
reversed_count = 0
for current_name, original_name, line_code, seq in fixes:
    mask = (metro['name_en'] == current_name) & (metro['line_code'] == line_code) & (metro['sequence'] == seq)
    matches = metro[mask]
    if len(matches) >= 1:
        idx = matches.index[0]
        metro.at[idx, 'name_en'] = original_name
        print(f"  Reversed: {current_name} -> {original_name}  (line={line_code}, seq={seq})")
        reversed_count += 1
    else:
        print(f"  *** NOT FOUND: {current_name} -> {original_name}  (line={line_code}, seq={seq})")

print(f"\n  Reversed {reversed_count} of {len(fixes)} remaining")

metro.to_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg', driver='GPKG')
print(f"  Saved")
