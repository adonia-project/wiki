import geopandas as gpd
import sys, math
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')

# Find Okami Chuo for reference
chuo = None
for _, r in metro.iterrows():
    if 'Okami Chuo' in str(r.get('name_en', '')):
        chuo = r.geometry; break

def dk(p1, p2):
    dx=(p1.x-p2.x)*106.5; dy=(p1.y-p2.y)*111.0
    return math.sqrt(dx*dx+dy*dy)

# Byakudou-cho (N) — seq 27 and 28
print("=== Byakudou-cho (N) — line N seq 27 vs 28 ===")
n_line = metro[metro['line_code'] == 'N'].sort_values('sequence')
for seq in [25, 26, 27, 28, 29, 30]:
    row = n_line[n_line['sequence'] == seq]
    if len(row) > 0:
        r = row.iloc[0]
        d = dk(r.geometry, chuo) if chuo else 0
        print(f"  N{int(seq):02d}  {r['name_en']:<25s}  {d:.1f}km from Chuo  ({r.geometry.y:.4f}, {r.geometry.x:.4f})")

# Check relative position of N27 vs N28
n27 = n_line[n_line['sequence'] == 27].iloc[0]
n28 = n_line[n_line['sequence'] == 28].iloc[0]
print(f"\n  N27 lat={n27.geometry.y:.4f}, N28 lat={n28.geometry.y:.4f}")
print(f"  N27 is {'NORTH' if n27.geometry.y > n28.geometry.y else 'SOUTH'} of N28")
print(f"  Distance between them: {dk(n27.geometry, n28.geometry):.1f}km")

# Byakudou-machi (H) — seq 7 and 22
print("\n=== Byakudou-machi (H) — line H seq 7 vs 22 ===")
h_line = metro[metro['line_code'] == 'H'].sort_values('sequence')
for seq in [5, 6, 7, 8, 9, 20, 21, 22, 24, 25]:
    row = h_line[h_line['sequence'] == seq]
    if len(row) > 0:
        r = row.iloc[0]
        d = dk(r.geometry, chuo) if chuo else 0
        print(f"  H{int(seq):02d}  {r['name_en']:<25s}  {d:.1f}km from Chuo  ({r.geometry.y:.4f}, {r.geometry.x:.4f})")

h7 = h_line[h_line['sequence'] == 7].iloc[0]
h22 = h_line[h_line['sequence'] == 22].iloc[0]
print(f"\n  H7 lat={h7.geometry.y:.4f}, H22 lat={h22.geometry.y:.4f}")
print(f"  H7 is {'NORTH' if h7.geometry.y > h22.geometry.y else 'SOUTH'} of H22")
print(f"  Distance between them: {dk(h7.geometry, h22.geometry):.1f}km")

# Also check what wards they're in
print("\n=== Wards ===")
wards = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI_WARDS.gpkg')
for label, pt in [("N27", n27.geometry), ("N28", n28.geometry), ("H7", h7.geometry), ("H22", h22.geometry)]:
    w = None
    for _, wr in wards.iterrows():
        if wr.geometry.contains(pt):
            w = wr.get('ward', '?')
            break
    print(f"  {label}: ward={w}")
