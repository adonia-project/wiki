import os, sys

# SVG template based on the Miyoshi Line roundel
# Structure: colored circle + white (or dark) letter path in center
# ViewBox: 0 0 160 160.4
# Circle: cx=80, cy=80, r=80

# Line colors (from GIS/wiki data)
line_colors = {
    'A': '#32CD32',  # Asahi - lime green
    'B': '#4169E1',  # Nanboku - royal blue
    'C': '#009E60',  # Chuo - green
    'D': '#663300',  # Tedorigawa - brown
    'G': '#008080',  # Tokushige - teal
    'H': '#dc143c',  # Hitotsubashi - crimson
    'I': '#d46f09',  # Imaichi - orange
    'K': '#910f91',  # Tokuyama - purple
    'M': '#9370db',  # Miyoshi - lavender (already exists)
    'N': '#ff0099',  # Nagata - pink/magenta
    'P': '#71a7d8',  # Port Town - light blue
    'S': '#ffd700',  # Shitayanagi - gold (LIGHT - needs dark text)
    'T': '#f4a460',  # Tozai - sandy brown (LIGHT - needs dark text)
}

# For light-colored backgrounds, use dark text instead of white
light_colors = {'S': '#ffd700', 'T': '#f4a460', 'P': '#71a7d8', 'A': '#32CD32'}

# Letter paths - I need to create simple geometric letter paths
# Each letter is centered in the 160x160 circle
# The Miyoshi "M" path is: M43.4,45h16.1l21.6,29.5,20.4-29.5h15.1v70h-16v-44.6l-19.5,27.3h-2.3l-19.4-27v44.3h-16V45Z
# This is a 70px tall letter (from y=45 to y=115), centered at x=80

# I'll create similar geometric letter paths for each line code
# Letters are approximately 70px tall, centered in the 160px circle

letter_paths = {
    'A': 'M45,115 L80,45 L115,115 L100,115 L80,72 L60,115 Z M53,95 L107,95 L107,107 L53,107 Z',
    'B': 'M50,45 L50,115 L85,115 Q105,115 105,100 Q105,87 90,83 Q100,80 100,67 Q100,45 80,45 Z M62,55 L62,78 L80,78 Q88,78 88,67 Q88,55 80,55 Z M62,88 L62,105 L82,105 Q92,105 92,97 Q92,88 82,88 Z',
    'C': 'M115,55 Q95,45 80,45 Q55,45 55,80 Q55,115 80,115 Q95,115 115,105 L108,95 Q95,103 80,103 Q67,103 67,80 Q67,57 80,57 Q95,57 108,65 Z',
    'D': 'M50,45 L50,115 L78,115 Q110,115 110,80 Q110,45 78,45 Z M62,55 L62,105 L78,105 Q98,105 98,80 Q98,55 78,55 Z',
    'G': 'M115,55 Q95,45 80,45 Q55,45 55,80 Q55,115 80,115 Q100,115 112,105 L112,82 L85,82 L85,94 L100,94 L100,98 Q90,103 80,103 Q67,103 67,80 Q67,57 80,57 Q95,57 108,65 Z',
    'H': 'M50,45 L50,115 L62,115 L62,82 L98,82 L98,115 L110,115 L110,45 L98,45 L98,70 L62,70 L62,45 Z',
    'I': 'M55,45 L105,45 L105,57 L85,57 L85,103 L105,103 L105,115 L55,115 L55,103 L75,103 L75,57 L55,57 Z',
    'K': 'M50,45 L50,115 L62,115 L62,83 L93,115 L108,115 L77,80 L108,45 L93,45 L62,72 L62,45 Z',
    'M': 'M43.4,45h16.1l21.6,29.5,20.4-29.5h15.1v70h-16v-44.6l-19.5,27.3h-2.3l-19.4-27v44.3h-16V45Z',
    'N': 'M50,45 L50,115 L62,115 L98,67 L98,115 L110,115 L110,45 L98,45 L62,93 L62,45 Z',
    'P': 'M50,45 L50,115 L62,115 L62,88 L82,88 Q105,88 105,67 Q105,45 82,45 Z M62,55 L62,78 L82,78 Q93,78 93,67 Q93,55 82,55 Z',
    'S': 'M110,55 Q95,45 80,45 Q58,45 58,63 Q58,78 80,82 Q100,85 100,97 Q100,105 80,105 Q65,105 53,97 L53,85 Q65,93 80,93 Q88,93 88,97 Q88,100 80,100 Q72,100 72,97 Q72,93 80,90 Q102,85 102,65 Q102,55 80,55 Q68,55 58,60 L58,50 Q70,45 80,45 Q92,45 100,50 Z',
    'T': 'M45,45 L115,45 L115,57 L90,57 L90,115 L78,115 L78,57 L45,57 Z',
}

output_dir = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\roundels'
os.makedirs(output_dir, exist_ok=True)

for line_code, color in line_colors.items():
    if line_code == 'M':
        continue  # Already exists

    text_color = '#000000' if color in light_colors.values() else '#fff'

    # Determine if this is a light color
    is_light = color in [line_colors[c] for c in light_colors]

    if is_light:
        text_color = '#1a1a1a'
    else:
        text_color = '#fff'

    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg id="Layer_1" data-name="Layer 1" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 160.4">
  <defs>
    <style>
      .cls-1 {{
        fill: none;
      }}

      .cls-2 {{
        fill: {color};
      }}

      .cls-3 {{
        fill: {text_color};
      }}
    </style>
  </defs>
  <circle class="cls-2" cx="80" cy="80" r="80"/>
  <g>
    <circle class="cls-1" cx="80" cy="80" r="80"/>
    <path class="cls-3" d="{letter_paths[line_code]}"/>
  </g>
</svg>'''

    line_names = {
        'A': 'Asahi', 'B': 'Nanboku', 'C': 'Chuo', 'D': 'Tedorigawa',
        'G': 'Tokushige', 'H': 'Hitotsubashi', 'I': 'Imaichi',
        'K': 'Tokuyama', 'N': 'Nagata', 'P': 'Nanko Port Town',
        'S': 'Shitayanagi', 'T': 'Tozai'
    }

    filename = f"Okami Metro {line_names[line_code]} line symbol.svg"
    filepath = os.path.join(output_dir, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(svg)
    print(f"Created: {filename} (color: {color}, text: {text_color})")

print(f"\n{len(line_colors) - 1} roundels created in {output_dir}")
