# Original positions from the current template
# These are the working positions that just need small adjustments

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

# Apply adjustments based on user feedback
# Format: (x, y) where positive y means "down" (more negative in label coords)

adjusted_positions = original_positions.copy()

# Specific adjustments from user:
# Miyagi: lower by ~5px
adjusted_positions["Miyagi"] = (adjusted_positions["Miyagi"][0], adjusted_positions["Miyagi"][1] - 5)

# Iwate: move 25px down
adjusted_positions["Iwate"] = (adjusted_positions["Iwate"][0], adjusted_positions["Iwate"][1] - 25)

# Akita: 15px down
adjusted_positions["Akita"] = (adjusted_positions["Akita"][0], adjusted_positions["Akita"][1] - 15)

# Fukushima: move down (use 20px)
adjusted_positions["Fukushima"] = (adjusted_positions["Fukushima"][0], adjusted_positions["Fukushima"][1] - 20)

# Hirogawa: move down (use 20px)
adjusted_positions["Hirogawa"] = (adjusted_positions["Hirogawa"][0], adjusted_positions["Hirogawa"][1] - 20)

# Okazaki: move down (use 20px)
adjusted_positions["Okazaki"] = (adjusted_positions["Okazaki"][0], adjusted_positions["Okazaki"][1] - 20)

# Tosa: move down (use 15px)
adjusted_positions["Tosa"] = (adjusted_positions["Tosa"][0], adjusted_positions["Tosa"][1] - 15)

# Okayama: 30-40px down (use 35px)
adjusted_positions["Okayama"] = (adjusted_positions["Okayama"][0], adjusted_positions["Okayama"][1] - 35)

# Kochi: move down (use 25px)
adjusted_positions["Kochi"] = (adjusted_positions["Kochi"][0], adjusted_positions["Kochi"][1] - 25)

# Saitama: move down (use 25px)
adjusted_positions["Saitama"] = (adjusted_positions["Saitama"][0], adjusted_positions["Saitama"][1] - 25)

# Obama: move down (use 20px)
adjusted_positions["Obama"] = (adjusted_positions["Obama"][0], adjusted_positions["Obama"][1] - 20)

# Nagato: move down (use 20px)
adjusted_positions["Nagato"] = (adjusted_positions["Nagato"][0], adjusted_positions["Nagato"][1] - 20)

# Mizuno: move down (use 20px)
adjusted_positions["Mizuno"] = (adjusted_positions["Mizuno"][0], adjusted_positions["Mizuno"][1] - 20)

# Sakai: move down (use 20px)
adjusted_positions["Sakai"] = (adjusted_positions["Sakai"][0], adjusted_positions["Sakai"][1] - 20)

# Print the adjusted positions in template order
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

print("=== ADJUSTED TEMPLATE ===")
print()
for name in template_order:
    if name in adjusted_positions:
        x, y = adjusted_positions[name]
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
