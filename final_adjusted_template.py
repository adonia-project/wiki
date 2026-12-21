#!/usr/bin/env python3
"""
Apply small adjustments to the ORIGINAL working positions.
The original template positions were correct - just need minor tweaks.
"""

# Original positions from the working template (these were correct!)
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

# Apply adjustments (move down = increase y value = more negative)
# Format: (x_adjustment, y_adjustment)
adjustments = {
    "Miyagi": (0, -5),      # lower by 5px
    "Iwate": (0, -25),      # move 25px down
    "Akita": (0, -15),      # 15px down
    "Fukushima": (0, -20),  # move down ~20px
    "Hirogawa": (0, -20),   # move down ~20px
    "Okazaki": (0, -20),    # move down ~20px
    "Tosa": (0, -20),       # move down ~20px
    "Okayama": (0, -35),    # 30-40px down
    "Kochi": (0, -25),      # move down ~25px
    "Saitama": (0, -25),    # move down ~25px
    "Obama": (0, -20),      # move down ~20px
    "Nagato": (0, -20),     # move down ~20px
    "Mizuno": (0, -20),     # move down ~20px
    "Sakai": (0, -20),      # move down ~20px
}

# Calculate new positions
new_positions = {}
for name, (ox, oy) in original_positions.items():
    if name in adjustments:
        dx, dy = adjustments[name]
        new_positions[name] = (ox + dx, oy + dy)
    else:
        new_positions[name] = (ox, oy)

# Print the template
print("=== CORRECTED TEMPLATE (with adjustments) ===\n")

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
    "Okami": "OMA",
    "Toyozawa": "TMA",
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

print("\n\n=== ADJUSTMENTS MADE ===")
for name, (dx, dy) in adjustments.items():
    old = original_positions[name]
    new = new_positions[name]
    print(f"{name}: ({old[0]},{old[1]}) -> ({new[0]},{new[1]}) (delta: {dx},{dy})")
