import re
p = r"B:\02_GIT CONNECTED\wiki\maps\regions\build_regions.py"
src = open(p, encoding="utf-8").read()

# reassign Harujima prefectures to the confirmed 8-region scheme
reassign = {
    '"OK-03", "Akita", "Urakawa"': '"OK-03", "Akita", "Tokami"',
    '"OK-06", "Ishiwara", "Urakawa"': '"OK-06", "Ishiwara", "Urakawa"',  # stays
    '"OK-07", "Iwate", "Urakawa"': '"OK-07", "Iwate", "Tokami"',
    '"OK-09", "Okazaki", "Okami"': '"OK-09", "Okazaki", "Urakawa"',
    '"OK-11", "Yamagata", "Okami"': '"OK-11", "Yamagata", "Tokami"',
    '"OK-12", "Yonezawa", "Okami"': '"OK-12", "Yonezawa", "Tokami"',
    '"OK-10", "Tokuyama", "Okami"': '"OK-10", "Tokuyama", "Tokami"',
    '"OK-05", "Hirogawa", "Okami"': '"OK-05", "Hirogawa", "Urakawa"',
    '"OK-08", "Kofu", "Okami"': '"OK-08", "Kofu", "Urakawa"',
}
for old, new in reassign.items():
    assert old in src, old
    src = src.replace(old, new)

# ISLAND map: drop Okami region
src = src.replace('"Tokami": "Harujima", "Okami": "Harujima", "Urakawa": "Harujima",',
                  '"Tokami": "Harujima", "Urakawa": "Harujima",')

# COLORS: drop Okami, recolor Sanzu for adjacency contrast with Soma
src = src.replace('    "Okami": "#e8b4b8",\n', '')
src = src.replace('"Sanzu": "#e0c0f0",', '"Sanzu": "#f0c8e0",')

# KANJI: drop Okami
src = src.replace('"Tokami": "都見", "Okami": "岡見", "Urakawa": "浦川", "Ishijima": "石島",',
                  '"Tokami": "都見", "Urakawa": "浦川", "Ishijima": "石島",')

# REGION_ORDER: drop Okami
src = src.replace('REGION_ORDER = ["Tokami", "Okami", "Urakawa", "Ishijima", "Miseto", "Soma",',
                  'REGION_ORDER = ["Tokami", "Urakawa", "Ishijima", "Miseto", "Soma",')

open(p, "w", encoding="utf-8").write(src)
print("patched")
