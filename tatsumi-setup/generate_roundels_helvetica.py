import os, sys
sys.stdout.reconfigure(encoding='utf-8')

# Use Helvetica-style sans-serif text elements instead of hand-crafted paths
# The SVG will use <text> with font-family="Helvetica, Arial, sans-serif"
# This renders correctly in browsers and on MediaWiki

line_colors = {
    'A': '#32CD32', 'B': '#4169E1', 'C': '#009E60', 'D': '#663300',
    'G': '#008080', 'H': '#dc143c', 'I': '#d46f09', 'K': '#910f91',
    'M': '#9370db', 'N': '#ff0099', 'P': '#71a7d8', 'S': '#ffd700', 'T': '#f4a460',
}

light_colors = {'#ffd700', '#f4a460', '#71a7d8', '#32CD32'}

line_names = {
    'A': 'Asahi', 'B': 'Nanboku', 'C': 'Chuo', 'D': 'Tedorigawa',
    'G': 'Tokushige', 'H': 'Hitotsubashi', 'I': 'Imaichi',
    'K': 'Tokuyama', 'M': 'Miyoshi', 'N': 'Nagata',
    'P': 'Nanko Port Town', 'S': 'Shitayanagi', 'T': 'Tozai'
}

output_dir = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\roundels'
os.makedirs(output_dir, exist_ok=True)

for line_code, color in line_colors.items():
    if line_code == 'M':
        continue

    text_color = '#1a1a1a' if color in light_colors else '#fff'

    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 160">
  <circle cx="80" cy="80" r="80" fill="{color}"/>
  <text x="80" y="80" text-anchor="middle" dominant-baseline="central"
        font-family="Helvetica, Arial, sans-serif" font-size="100"
        font-weight="bold" fill="{text_color}">{line_code}</text>
</svg>'''

    filename = f"Okami Metro {line_names[line_code]} line symbol.svg"
    filepath = os.path.join(output_dir, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(svg)
    print(f"Created: {filename}")

print(f"\n12 roundels created")
