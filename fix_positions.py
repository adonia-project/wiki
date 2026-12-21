# Original positions from the current template
original_positions = {
    "Aomori": (-669, -685),
    "Oita": (-767, -605),
    "Kii": (-619, -594),
    "Sakai": (-508, -592),
    "Mutsu": (-571, -584),
    "Uruwa": (-572, -528),
    "Mizuno": (-536, -526),
    "Nagato": (-501, -509),
    "Kagami": (-535, -502),
    "Obama": (-444, -481),
    "Nagayama": (-454, -456),
    "Ise": (-400, -445),
    "Mito": (-403, -432),
    "Kurosaki": (-439, -428),
    "Seto": (-410, -398),
    "Toyozawa": (-395, -416),
    "Mie": (-356, -415),
    "Saitama": (-292, -383),
    "Kochi": (-259, -382),
    "Okayama": (-218, -369),
    "Shiogami": (-299, -358),
    "Tosa": (-183, -353),
    "Naruto": (-196, -339),
    "Suzuka": (-360, -316),
    "Hirogawa": (-166, -312),
    "Ishiwara": (-198, -298),
    "Kofu": (-155, -284),
    "Okazaki": (-116, -271),
    "Fukushima": (-76, -263),
    "Tokuyama": (-125, -261),
    "Yonezawa": (-89, -248),
    "Okami": (-103, -243),
    "Tachibara": (-331, -235),
    "Akita": (-66, -233),
    "Miyagi": (-23, -233),
    "Yamagata": (-97, -232),
    "Kiso": (-361, -227),
    "Shimabara": (-332, -213),
    "Haruno": (-360, -189),
    "Iwate": (-58, -185),
    "Ehime": (-325, -184),
    "Tochigi": (-341, -161),
    "Shiga": (-325, -159),
    "Noto": (-357, -157),
    "Ishijima": (-346, -139),
    "Gunma": (-319, -136),
    "Aizawa": (-312, -118),
    "Ogasawara": (-246, -32),
}

# Adjustments requested by user (move DOWN by N pixels)
# In the label system, moving DOWN means making y MORE NEGATIVE
adjustments = {
    "Miyagi": 5,      # lower by 5px
    "Iwate": 25,      # move 25px down
    "Akita": 15,      # 15px down
    "Fukushima": 20,  # move down ~20px
    "Hirogawa": 20,   # move down ~20px
    "Okazaki": 20,    # move down ~20px
    "Tosa": 20,       # move down ~20px
    "Okayama": 35,    # 30-40px down
    "Kochi": 25,      # move down ~25px
    "Saitama": 25,    # move down ~25px
    "Obama": 20,      # move down ~20px
    "Nagato": 20,     # move down ~20px
    "Mizuno": 20,     # move down ~20px
    "Sakai": 20,      # move down ~20px
}

# Apply adjustments
new_positions = {}
for name, (x, y) in original_positions.items():
    if name in adjustments:
        # Move DOWN means make y more negative
        new_y = y - adjustments[name]
        new_positions[name] = (x, new_y)
    else:
        new_positions[name] = (x, y)

# Print the new template
print("=== CORRECTED TEMPLATE (with adjustments) ===")
print()

template_order = [
    "Aomori", "Oita", "Kii", "Sakai", "Mutsu", "Uruwa", "Mizuno", "Nagato",
    "Kagami", "Obama", "Nagayama", "Ise", "Mito", "Kurosaki", "Seto",
    "Toyozawa", "Mie", "Saitama", "Kochi", "Okayama", "Shiogami", "Tosa",
    "Naruto", "Suzuka", "Hirogawa", "Ishiwara", "Kofu", "Okazaki",
    "Fukushima", "Tokuyama", "Yonezawa", "Okami", "Tachibara", "Akita",
    "Miyagi", "Yamagata", "Kiso", "Shimabara", "Haruno", "Iwate", "Ehime",
    "Tochigi", "Shiga", "Noto", "Ishijima", "Gunma", "Aizawa", "Ogasawara"
]

display_names = {
    "Okami": "OMA", "Toyozawa": "TMA",
}

for name in template_order:
    if name in new_positions:
        x, y = new_positions[name]
        display = display_names.get(name, name)
        if name in ["Okami", "Toyozawa"]:
            flagicon = f"{name} Metropolis"
            link = f"{name} Metropolis"
        else:
            flagicon = f"{name} Prefecture"
            link = f"{name} Prefecture"
        line = "{{Image label|x=" + str(x) + "|y=" + str(y) + "|scale={{{width|-1}}}|text= {{small|{{flagicon|" + flagicon + "}}<br>'''[[" + link + "|" + display + "]]'''}}}}"
        print(line)
    else:
        print(f"!!! {name}: POSITION NOT FOUND !!!")

# Also print comparison
print("\n\n=== COMPARISON ===")
print(f"{'Prefecture':>15} {'Old X':>6} {'Old Y':>6} {'New X':>6} {'New Y':>6}")
for name in template_order:
    if name in original_positions and name in new_positions:
        ox, oy = original_positions[name]
        nx, ny = new_positions[name]
        print(f"{name:>15} {ox:>6} {oy:>6} {nx:>6} {ny:>6}")
