import re
import math

# Read the SVG
with open(r'B:\02_GIT CONNECTED\wiki\prefectures_wikipedia_style.svg', 'r', encoding='utf-8') as f:
    content = f.read()

SVG_W = 2002.689
SVG_H = 1782.483
IMG_W = 850
SCALE = IMG_W / SVG_W  # 0.4244

# Parse all polygons
all_polys = re.findall(r'<polygon([^>]*)>', content)
poly_data = []
for i, p in enumerate(all_polys):
    points_match = re.search(r'points="([^"]*)"', p)
    if not points_match:
        continue
    pts_str = points_match.group(1)
    coords = pts_str.split()
    xs = []
    ys = []
    for j in range(0, len(coords)-1, 2):
        try:
            xs.append(float(coords[j]))
            ys.append(float(coords[j+1]))
        except:
            pass
    if xs and ys:
        cx = sum(xs) / len(xs)
        cy = sum(ys) / len(ys)
        area = len(xs)
        poly_data.append({
            'idx': i,
            'cx': cx, 'cy': cy,
            'area': area,
            'min_x': min(xs), 'max_x': max(xs),
            'min_y': min(ys), 'max_y': max(ys),
        })

def svg_to_label(svg_x, svg_y):
    """Convert SVG coordinates to Image label x/y values"""
    img_x = svg_x * SCALE + 6
    img_y = svg_y * SCALE + 8
    return (-round(img_x), -round(img_y))

def compute_centroid(polys, x_min=None, x_max=None, y_min=None, y_max=None):
    """Compute area-weighted centroid of polygons within a bounding box"""
    filtered = polys[:]
    if x_min is not None:
        filtered = [p for p in filtered if p['cx'] >= x_min]
    if x_max is not None:
        filtered = [p for p in filtered if p['cx'] < x_max]
    if y_min is not None:
        filtered = [p for p in filtered if p['cy'] >= y_min]
    if y_max is not None:
        filtered = [p for p in filtered if p['cy'] < y_max]
    if not filtered:
        return None
    total_area = sum(p['area'] for p in filtered)
    cx = sum(p['cx'] * p['area'] for p in filtered) / total_area
    cy = sum(p['cy'] * p['area'] for p in filtered) / total_area
    return (cx, cy)

# Now I need to carefully assign each prefecture to a position.
# The key is the Y-shaped archipelago:
# - Yagikoshu is the stem (south, SVG y > 1100)
# - Harujima is the left branch (northwest, SVG y < 600)
# - Ishijima is the right branch (northeast, SVG y 600-1100)

# From the Okaiken article: "The Okaiken Islands make a shape of the letter Y
# from the island of Yagikoshu, then splitting to 2 sections to form the
# islands of Harujima and Ishijima."

# So the Y-shape has:
# - Stem at the bottom (Yagikoshu, south)
# - Two branches at the top (Harujima left, Ishijima right)

# Looking at the SVG polygon distribution:
# Harujima: x 31-1381, y 9-618 (LEFT branch of the Y)
# Ishijima: x 153-1157, y 561-1145 (RIGHT branch of the Y)
# Yagikoshu: x 877-1914, y 1077-1756 (STEM of the Y, at bottom)

# Wait, but Harujima extends to x=1381 which is quite far right.
# And Ishijima starts at x=153 which is quite far left.
# Let me reconsider the layout.

# Actually, looking at the bounding boxes:
# Harujima western landmass: x 31-332, y 407-615
# Harujima eastern landmass: x 529-1381, y 9-618
# Ishijima western landmass: x 153-532, y 574-940
# Ishijima eastern landmass: x 441-1157, y 561-1145
# Yagikoshu western landmass: x 877-1485, y 1077-1701
# Yagikoshu eastern landmass: x 1409-1914, y 1368-1756

# The Y-shape: Harujima is the LEFT branch (upper-left), Ishijima is the RIGHT branch (upper-right)
# But wait - Harujima's eastern landmass extends to x=1381, which overlaps with
# Ishijima's eastern landmass (x up to 1157). This suggests the islands are
# more side-by-side than left-right.

# Let me reconsider: maybe the Y-shape is oriented differently.
# The stem (Yagikoshu) is at the bottom-center.
# The left branch (Harujima) goes upper-left.
# The right branch (Ishijima) goes upper-right.

# But the SVG shows Harujima at x 31-1381 (wider) and Ishijima at x 153-1157 (narrower).
# This doesn't match a simple left-right split.

# Let me look at the actual map image on the wiki to verify.
# For now, I'll use the polygon distribution to estimate positions.

# IMPORTANT: The key issue is that the current labels are ALL shifted up by one island.
# Harujima prefectures are placed in the Harujima SVG area (correct)
# Ishijima prefectures are placed in the Harujima SVG area (WRONG - should be in Ishijima area)
# Yagikoshu prefectures are placed in the Ishijima SVG area (WRONG - should be in Yagikoshu area)

# Wait, let me re-check the current label positions:
# Current Aomori (Yagikoshu): SVG(1563, 1597) - this IS in the Yagikoshu area! 
# Current Okami (Harujima): SVG(229, 554) - this IS in the Harujima area!
# Current Gunma (Ishijima): SVG(737, 302) - this is in the HARUJIMA area (y<600), WRONG!

# So the issue is specifically that ISHIJIMA prefectures are placed in the HARUJIMA area.
# The Yagikoshu prefectures seem to be roughly in the right area.

# Let me verify more carefully:
# Current positions (from earlier analysis):
# Ishijima prefectures:
#   Gunma: SVG(737, 302) - HARUJIMA area (y<600) - WRONG
#   Shiga: SVG(752, 356) - HARUJIMA area - WRONG
#   Ishijima: SVG(801, 309) - HARUJIMA area - WRONG
#   Tochigi: SVG(789, 360) - HARUJIMA area - WRONG
#   Aizawa: SVG(721, 259) - HARUJIMA area - WRONG
#   Noto: SVG(827, 351) - HARUJIMA area - WRONG
#   Shimabara: SVG(768, 483) - HARUJIMA area - WRONG
#   Ehime: SVG(752, 415) - HARUJIMA area - WRONG
#   Haruno: SVG(834, 426) - HARUJIMA area - WRONG
#   Tachibara: SVG(766, 535) - HARUJIMA area - WRONG
#   Kiso: SVG(836, 516) - HARUJIMA area - WRONG
#   Suzuka: SVG(834, 726) - ISHIJIMA area - CORRECT!
#   Ogasawara: SVG(565, 57) - HARUJIMA area - probably correct (it's an island)

# So 11 out of 12 Ishijima prefectures are in the WRONG area!
# Only Suzuka is correctly placed.

# And for Yagikoshu prefectures:
#   Mie: SVG(825, 959) - ISHIJIMA area - WRONG (should be y>1100)
#   Saitama: SVG(674, 884) - ISHIJIMA area - WRONG
#   Kochi: SVG(596, 881) - ISHIJIMA area - WRONG
#   etc.

# So the Yagikoshu prefectures are also shifted - they're in the Ishijima area
# instead of the Yagikoshu area.

# And the Harujima prefectures:
#   Okami: SVG(229, 554) - HARUJIMA area - CORRECT
#   Fukushima: SVG(165, 601) - border area - roughly correct
#   etc.

# So the pattern is: ALL labels are shifted UP by one island zone.
# - Harujima prefectures are in the Harujima zone (correct)
# - Ishijima prefectures are in the Harujima zone (wrong, should be in Ishijima zone)
# - Yagikoshu prefectures are in the Ishijima zone (wrong, should be in Yagikoshu zone)

# Now I need to compute the correct positions.
# For each prefecture, I need to find its position within the correct island.

# Let me now assign positions based on the sub-region analysis.

# HARUJIMA prefectures (SVG y < 600):
# The island has:
#   - Western landmass (x 31-332, y 407-615): 31 polygons
#   - Eastern landmass (x 529-1381, y 9-618): 50 polygons

# Sub-regions within Harujima:
# Urakawa (Miyagi, Iwate): Northern part of eastern landmass
# Okami (Okami, Fukushima, Yamagata, Yonezawa, Tokuyama, Okazaki): Central part
# Minami Harujima (Hirogawa, Kofu, Ishiwara): Southern/western part

# ISHIJIMA prefectures (SVG y 600-1100):
# The island has:
#   - Western landmass (x 153-532, y 574-940): 62 polygons
#   - Eastern landmass (x 441-1157, y 561-1145): 113 polygons

# Sub-regions within Ishijima:
# Asuka (Gunma, Shiga, Ishijima, Tochigi, Aizawa, Noto): Eastern part
# Oku (Shimabara, Ehime, Haruno): Western part
# Suzuka (Tachibara, Kiso, Suzuka): Southern part
# Ogasawara: Separate island (probably in the eastern part)

# YAGIKOSHU prefectures (SVG y > 1100):
# The island has:
#   - Western landmass (x 877-1485, y 1077-1701): 19 polygons
#   - Eastern landmass (x 1409-1914, y 1368-1756): 14 polygons

# Sub-regions within Yagikoshu:
# Nankai (Mutsu, Kii, Aomori, Oita, Mizuno, Uruwa, Sakai): Western part
# Kihoku (Nagayama, Kagami, Nagato, Obama): Northern/western part
# Miseto (Mie, Kurosaki, Mito, Seto, Toyozawa, Ise): Central part
# Mutsu (Tosa, Shiogami, Naruto, Okayama): Eastern part
# Nishi-Yagikoshu (Kochi, Saitama): Eastern part

# Now let me compute the actual positions.
# I'll use the polygon distribution within each sub-region to estimate
# the centroid for each prefecture.

# For each prefecture, I'll compute an approximate SVG coordinate
# based on its sub-region and relative position within that sub-region.

# Let me compute the sub-region centroids first
harujima = [p for p in poly_data if p['cy'] < 600]
ishijima = [p for p in poly_data if 600 <= p['cy'] < 1100]
yagikoshu = [p for p in poly_data if p['cy'] >= 1100]

# HARUJIMA sub-regions
# Urakawa: Northern Harujima (Iwate, Miyagi)
# These are in the far north of the eastern landmass
urakawa_c = compute_centroid(harujima, 600, 1000, 0, 250)
print(f"Urakawa: SVG{urakawa_c} -> label{svg_to_label(*urakawa_c) if urakawa_c else 'N/A'}")

# Okami region: Central Harujima
# Okami city is the capital, so it should be near the center
okami_c = compute_centroid(harujima, 600, 1000, 250, 450)
print(f"Okami region: SVG{okami_c} -> label{svg_to_label(*okami_c) if okami_c else 'N/A'}")

# Minami Harujima: Southern/western part
minami_c = compute_centroid(harujima, 0, 500, 400, 600)
print(f"Minami Harujima: SVG{minami_c} -> label{svg_to_label(*minami_c) if minami_c else 'N/A'}")

# ISHIJIMA sub-regions
# Asuka: Eastern Ishijima (Gunma, Shiga, Ishijima, Tochigi, Aizawa, Noto)
asuka_c = compute_centroid(ishijima, 500, 900, 600, 850)
print(f"\nAsuka: SVG{asuka_c} -> label{svg_to_label(*asuka_c) if asuka_c else 'N/A'}")

# Oku: Western Ishijima (Shimabara, Ehime, Haruno)
oku_c = compute_centroid(ishijima, 0, 500, 600, 900)
print(f"Oku: SVG{oku_c} -> label{svg_to_label(*oku_c) if oku_c else 'N/A'}")

# Suzuka: Southern Ishijima (Tachibara, Kiso, Suzuka)
suzuka_c = compute_centroid(ishijima, 300, 700, 850, 1100)
print(f"Suzuka: SVG{suzuka_c} -> label{svg_to_label(*suzuka_c) if suzuka_c else 'N/A'}")

# Ogasawara: Separate island
ogasawara_c = compute_centroid(ishijima, 900, 1200, 800, 1100)
print(f"Ogasawara: SVG{ogasawara_c} -> label{svg_to_label(*ogasawara_c) if ogasawara_c else 'N/A'}")

# YAGIKOSHU sub-regions
# Nankai: Western Yagikoshu (Mutsu, Kii, Aomori, Oita, Mizuno, Uruwa, Sakai)
nankai_c = compute_centroid(yagikoshu, 877, 1300, 1100, 1400)
print(f"\nNankai: SVG{nankai_c} -> label{svg_to_label(*nankai_c) if nankai_c else 'N/A'}")

# Kihoku: Northern Yagikoshu (Nagayama, Kagami, Nagato, Obama)
kihoku_c = compute_centroid(yagikoshu, 1100, 1500, 1100, 1400)
print(f"Kihoku: SVG{kihoku_c} -> label{svg_to_label(*kihoku_c) if kihoku_c else 'N/A'}")

# Miseto: Central Yagikoshu (Mie, Kurosaki, Mito, Seto, Toyozawa, Ise)
miseto_c = compute_centroid(yagikoshu, 1200, 1600, 1300, 1600)
print(f"Miseto: SVG{miseto_c} -> label{svg_to_label(*miseto_c) if miseto_c else 'N/A'}")

# Mutsu: Eastern Yagikoshu (Tosa, Shiogami, Naruto, Okayama)
mutsu_c = compute_centroid(yagikoshu, 1300, 1700, 1400, 1700)
print(f"Mutsu: SVG{mutsu_c} -> label{svg_to_label(*mutsu_c) if mutsu_c else 'N/A'}")

# Nishi-Yagikoshu: Far eastern (Kochi, Saitama)
nishi_c = compute_centroid(yagikoshu, 1600, 2000, 1400, 1800)
print(f"Nishi-Yagikoshu: SVG{nishi_c} -> label{svg_to_label(*nishi_c) if nishi_c else 'N/A'}")

# Now let me compute individual prefecture positions
# I'll spread each prefecture within its sub-region

print("\n\n=== INDIVIDUAL PREFECTURE POSITIONS ===")

# HARUJIMA
# Iwate: Far north of eastern landmass
iwate_c = compute_centroid(harujima, 600, 800, 0, 200)
print(f"Iwate: SVG{iwate_c} -> label{svg_to_label(*iwate_c) if iwate_c else 'N/A'}")

# Miyagi: North of eastern landmass, slightly east
miyagi_c = compute_centroid(harujima, 800, 1100, 0, 200)
print(f"Miyagi: SVG{miyagi_c} -> label{svg_to_label(*miyagi_c) if miyagi_c else 'N/A'}")

# Akita: North-central
akita_c = compute_centroid(harujima, 600, 800, 150, 300)
print(f"Akita: SVG{akita_c} -> label{svg_to_label(*akita_c) if akita_c else 'N/A'}")

# Yamagata: Central
yamagata_c = compute_centroid(harujima, 800, 1000, 150, 300)
print(f"Yamagata: SVG{yamagata_c} -> label{svg_to_label(*yamagata_c) if yamagata_c else 'N/A'}")

# Fukushima: Central-east
fukushima_c = compute_centroid(harujima, 1000, 1400, 150, 350)
print(f"Fukushima: SVG{fukushima_c} -> label{svg_to_label(*fukushima_c) if fukushima_c else 'N/A'}")

# Okami: Central (capital)
okami_city_c = compute_centroid(harujima, 700, 900, 300, 450)
print(f"Okami: SVG{okami_city_c} -> label{svg_to_label(*okami_city_c) if okami_city_c else 'N/A'}")

# Yonezawa: Central-west
yonezawa_c = compute_centroid(harujima, 600, 800, 300, 450)
print(f"Yonezawa: SVG{yonezawa_c} -> label{svg_to_label(*yonezawa_c) if yonezawa_c else 'N/A'}")

# Tokuyama: South-central
tokuyama_c = compute_centroid(harujima, 800, 1000, 450, 600)
print(f"Tokuyama: SVG{tokuyama_c} -> label{svg_to_label(*tokuyama_c) if tokuyama_c else 'N/A'}")

# Okazaki: South-east
okazaki_c = compute_centroid(harujima, 1000, 1400, 350, 550)
print(f"Okazaki: SVG{okazaki_c} -> label{svg_to_label(*okazaki_c) if okazaki_c else 'N/A'}")

# Hirogawa: Western landmass, north
hirogawa_c = compute_centroid(harujima, 100, 250, 400, 550)
print(f"Hirogawa: SVG{hirogawa_c} -> label{svg_to_label(*hirogawa_c) if hirogawa_c else 'N/A'}")

# Kofu: Western landmass, south
kofu_c = compute_centroid(harujima, 200, 350, 500, 620)
print(f"Kofu: SVG{kofu_c} -> label{svg_to_label(*kofu_c) if kofu_c else 'N/A'}")

# Ishiwara: Western landmass
ishiwara_c = compute_centroid(harujima, 0, 200, 450, 600)
print(f"Ishiwara: SVG{ishiwara_c} -> label{svg_to_label(*ishiwara_c) if ishiwara_c else 'N/A'}")

# ISHIJIMA
# Aizawa: Eastern Ishijima, north
aizawa_c = compute_centroid(ishijima, 700, 900, 600, 750)
print(f"\nAizawa: SVG{aizawa_c} -> label{svg_to_label(*aizawa_c) if aizawa_c else 'N/A'}")

# Noto: Eastern Ishijima, north
noto_c = compute_centroid(ishijima, 800, 1000, 600, 750)
print(f"Noto: SVG{noto_c} -> label{svg_to_label(*noto_c) if noto_c else 'N/A'}")

# Gunma: Eastern Ishijima, central
gunma_c = compute_centroid(ishijima, 600, 800, 700, 850)
print(f"Gunma: SVG{gunma_c} -> label{svg_to_label(*gunma_c) if gunma_c else 'N/A'}")

# Tochigi: Eastern Ishijima, central
tochigi_c = compute_centroid(ishijima, 800, 1000, 700, 850)
print(f"Tochigi: SVG{tochigi_c} -> label{svg_to_label(*tochigi_c) if tochigi_c else 'N/A'}")

# Shiga: Eastern Ishijima, central
shiga_c = compute_centroid(ishijima, 500, 700, 700, 850)
print(f"Shiga: SVG{shiga_c} -> label{svg_to_label(*shiga_c) if shiga_c else 'N/A'}")

# Ishijima: Eastern Ishijima, central
ishijima_c = compute_centroid(ishijima, 700, 900, 750, 900)
print(f"Ishijima: SVG{ishijima_c} -> label{svg_to_label(*ishijima_c) if ishijima_c else 'N/A'}")

# Shimabara: Western Ishijima, north
shimabara_c = compute_centroid(ishijima, 0, 300, 600, 750)
print(f"Shimabara: SVG{shimabara_c} -> label{svg_to_label(*shimabara_c) if shimabara_c else 'N/A'}")

# Ehime: Western Ishijima, central
ehime_c = compute_centroid(ishijima, 200, 450, 700, 850)
print(f"Ehime: SVG{ehime_c} -> label{svg_to_label(*ehime_c) if ehime_c else 'N/A'}")

# Haruno: Western Ishijima, south
haruno_c = compute_centroid(ishijima, 300, 550, 800, 950)
print(f"Haruno: SVG{haruno_c} -> label{svg_to_label(*haruno_c) if haruno_c else 'N/A'}")

# Tachibara: Southern Ishijima
tachibara_c = compute_centroid(ishijima, 400, 650, 850, 1000)
print(f"Tachibara: SVG{tachibara_c} -> label{svg_to_label(*tachibara_c) if tachibara_c else 'N/A'}")

# Kiso: Southern Ishijima
kiso_c = compute_centroid(ishijima, 500, 700, 850, 1000)
print(f"Kiso: SVG{kiso_c} -> label{svg_to_label(*kiso_c) if kiso_c else 'N/A'}")

# Suzuka: Southern Ishijima
suzuka_c = compute_centroid(ishijima, 700, 1000, 850, 1100)
print(f"Suzuka: SVG{suzuka_c} -> label{svg_to_label(*suzuka_c) if suzuka_c else 'N/A'}")

# Ogasawara: Separate island (far east)
ogasawara_c = compute_centroid(ishijima, 900, 1200, 900, 1100)
print(f"Ogasawara: SVG{ogasawara_c} -> label{svg_to_label(*ogasawara_c) if ogasawara_c else 'N/A'}")

# YAGIKOSHU
# Mutsu: Northern Yagikoshu
mutsu_c = compute_centroid(yagikoshu, 1000, 1200, 1100, 1300)
print(f"\nMutsu: SVG{mutsu_c} -> label{svg_to_label(*mutsu_c) if mutsu_c else 'N/A'}")

# Kii: Northern Yagikoshu
kii_c = compute_centroid(yagikoshu, 1100, 1300, 1100, 1250)
print(f"Kii: SVG{kii_c} -> label{svg_to_label(*kii_c) if kii_c else 'N/A'}")

# Aomori: Northern Yagikoshu
aomori_c = compute_centroid(yagikoshu, 1200, 1400, 1100, 1300)
print(f"Aomori: SVG{aomori_c} -> label{svg_to_label(*aomori_c) if aomori_c else 'N/A'}")

# Oita: Northern Yagikoshu
oita_c = compute_centroid(yagikoshu, 877, 1100, 1100, 1300)
print(f"Oita: SVG{oita_c} -> label{svg_to_label(*oita_c) if oita_c else 'N/A'}")

# Mizuno: Northern Yagikoshu
mizuno_c = compute_centroid(yagikoshu, 1000, 1200, 1250, 1400)
print(f"Mizuno: SVG{mizuno_c} -> label{svg_to_label(*mizuno_c) if mizuno_c else 'N/A'}")

# Uruwa: Northern Yagikoshu
uruwa_c = compute_centroid(yagikoshu, 1100, 1300, 1250, 1400)
print(f"Uruwa: SVG{uruwa_c} -> label{svg_to_label(*uruwa_c) if uruwa_c else 'N/A'}")

# Sakai: Northern Yagikoshu
sakai_c = compute_centroid(yagikoshu, 1200, 1400, 1250, 1400)
print(f"Sakai: SVG{sakai_c} -> label{svg_to_label(*sakai_c) if sakai_c else 'N/A'}")

# Nagayama: Kihoku region
nagayama_c = compute_centroid(yagikoshu, 1300, 1500, 1100, 1350)
print(f"Nagayama: SVG{nagayama_c} -> label{svg_to_label(*nagayama_c) if nagayama_c else 'N/A'}")

# Kagami: Kihoku region
kagami_c = compute_centroid(yagikoshu, 1100, 1300, 1300, 1450)
print(f"Kagami: SVG{kagami_c} -> label{svg_to_label(*kagami_c) if kagami_c else 'N/A'}")

# Nagato: Kihoku region
nagato_c = compute_centroid(yagikoshu, 1200, 1400, 1300, 1450)
print(f"Nagato: SVG{nagato_c} -> label{svg_to_label(*nagato_c) if nagato_c else 'N/A'}")

# Obama: Kihoku region
obama_c = compute_centroid(yagikoshu, 1300, 1500, 1300, 1450)
print(f"Obama: SVG{obama_c} -> label{svg_to_label(*obama_c) if obama_c else 'N/A'}")

# Mie: Miseto region
mie_c = compute_centroid(yagikoshu, 1300, 1500, 1350, 1500)
print(f"Mie: SVG{mie_c} -> label{svg_to_label(*mie_c) if mie_c else 'N/A'}")

# Kurosaki: Miseto region
kurosaki_c = compute_centroid(yagikoshu, 1200, 1400, 1400, 1550)
print(f"Kurosaki: SVG{kurosaki_c} -> label{svg_to_label(*kurosaki_c) if kurosaki_c else 'N/A'}")

# Mito: Miseto region
mito_c = compute_centroid(yagikoshu, 1300, 1500, 1400, 1550)
print(f"Mito: SVG{mito_c} -> label{svg_to_label(*mito_c) if mito_c else 'N/A'}")

# Seto: Miseto region
seto_c = compute_centroid(yagikoshu, 1400, 1600, 1350, 1500)
print(f"Seto: SVG{seto_c} -> label{svg_to_label(*seto_c) if seto_c else 'N/A'}")

# Toyozawa: Miseto region
toyozawa_c = compute_centroid(yagikoshu, 1400, 1600, 1400, 1550)
print(f"Toyozawa: SVG{toyozawa_c} -> label{svg_to_label(*toyozawa_c) if toyozawa_c else 'N/A'}")

# Ise: Miseto region
ise_c = compute_centroid(yagikoshu, 1500, 1700, 1350, 1500)
print(f"Ise: SVG{ise_c} -> label{svg_to_label(*ise_c) if ise_c else 'N/A'}")

# Tosa: Mutsu region
tosa_c = compute_centroid(yagikoshu, 1300, 1500, 1500, 1650)
print(f"Tosa: SVG{tosa_c} -> label{svg_to_label(*tosa_c) if tosa_c else 'N/A'}")

# Shiogami: Mutsu region
shiogami_c = compute_centroid(yagikoshu, 1400, 1600, 1500, 1650)
print(f"Shiogami: SVG{shiogami_c} -> label{svg_to_label(*shiogami_c) if shiogami_c else 'N/A'}")

# Naruto: Mutsu region
naruto_c = compute_centroid(yagikoshu, 1500, 1700, 1450, 1600)
print(f"Naruto: SVG{naruto_c} -> label{svg_to_label(*naruto_c) if naruto_c else 'N/A'}")

# Okayama: Mutsu region
okayama_c = compute_centroid(yagikoshu, 1600, 1800, 1400, 1550)
print(f"Okayama: SVG{okayama_c} -> label{svg_to_label(*okayama_c) if okayama_c else 'N/A'}")

# Kochi: Nishi-Yagikoshu
kochi_c = compute_centroid(yagikoshu, 1700, 2000, 1400, 1600)
print(f"Kochi: SVG{kochi_c} -> label{svg_to_label(*kochi_c) if kochi_c else 'N/A'}")

# Saitama: Nishi-Yagikoshu
saitama_c = compute_centroid(yagikoshu, 1600, 1900, 1450, 1650)
print(f"Saitama: SVG{saitama_c} -> label{svg_to_label(*saitama_c) if saito_c else 'N/A'}")
