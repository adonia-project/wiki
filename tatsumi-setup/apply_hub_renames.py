import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')

renames = [
    # (line_code, sequence, old_name, new_name)
    ('K', 14, 'Uramachi (K)', 'Yuki Daigaku (K)'),
    ('C', 26, 'Nagatacho (C)', 'Nagata-cho (C)'),
    ('D', 25, 'Nagatacho (D)', 'Nagata-cho (D)'),
    ('D', 12, 'Byakudou-cho (D)', 'Tama-Byakudou (D)'),
    ('S', 20, 'Byakudou-cho (S)', 'Tama-Byakudou (S)'),
    ('N', 27, 'Tama-Byakudou', 'Tama-Byakudou (N)'),
    ('H', 22, 'Byakudou-machi (H)', 'Hiiragi-cho (H)'),
    ('D', 14, 'Nagisa-Cho (D)', 'Nagisa-cho (D)'),
    ('S', 29, 'Byakudou-machi (S)', 'Terao Tabata (S)'),
    ('H', 7, 'Terao Tabata', 'Terao Tabata (H)'),
    ('I', 20, 'Mashita', 'Kachidoki (I)'),
    ('I', 4, 'Mizu-cho (I)', 'Mizumachi (I)'),
]

for lc, seq, old, new in renames:
    mask = (metro['line_code'] == lc) & (metro['sequence'] == seq)
    matches = metro[mask]
    if len(matches) > 0:
        idx = matches.index[0]
        current = metro.at[idx, 'name_en']
        if current == old:
            metro.at[idx, 'name_en'] = new
            print(f"  {lc}{int(seq):02d}  '{old}' -> '{new}'  OK")
        else:
            print(f"  {lc}{int(seq):02d}  EXPECTED '{old}' but found '{current}'  -- SKIPPING")
    else:
        print(f"  {lc}{int(seq):02d}  NOT FOUND  -- SKIPPING")

metro.to_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg', driver='GPKG')
print("\n  Saved. Verifying...")

metro2 = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
for lc, seq, old, new in renames:
    mask = (metro2['line_code'] == lc) & (metro2['sequence'] == seq)
    if len(mask) > 0 and mask.any():
        actual = metro2[mask].iloc[0]['name_en']
        status = 'OK' if actual == new else f'WRONG: got {actual}'
        print(f"  {lc}{int(seq):02d}  {status}")
