"""Convert Prefectures of Okaiken SVG to Wikipedia-style colors.

Simple text replacements:
- Add blue background rect (sea)
- Change land fill: #d8d8d8 -> #ffffff (white)
- Change stroke: #000 -> #aaa (thin grey)
- Change stroke-width: 1.75 -> 0.75 (thin)
"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open('B:/02_GIT CONNECTED/wiki/prefectures_original.svg', 'r', encoding='utf-8') as f:
    svg = f.read()

print(f'Original size: {len(svg)} chars')

# 1. Add blue background rect after the opening <svg> tag
# Find the viewBox tag and add a rect after it
bg_rect = '<rect width="2002.689" height="1782.483" fill="#c0d8ef"/>'  # Wikipedia sea blue
svg = svg.replace('</svg>', '')  # Remove closing tag temporarily
# Insert background rect right after the opening <svg ...> tag
# Find the end of the opening svg tag
svg_open_end = svg.find('>') + 1
svg = svg[:svg_open_end] + '\n' + bg_rect + '\n' + svg[svg_open_end:]
svg = svg + '</svg>'  # Re-add closing tag

# 2. Change polygon fills from grey to white
svg = svg.replace('fill="#d8d8d8"', 'fill="#ffffff"')

# 3. Change stroke from black to grey
svg = svg.replace('stroke="#000"', 'stroke="#aaaaaa"')

# 4. Change stroke-width from 1.75 to 0.75 (thin grey boundaries)
svg = svg.replace('stroke-width="1.75"', 'stroke-width="0.75"')

print(f'New size: {len(svg)} chars')

with open('B:/02_GIT CONNECTED/wiki/prefectures_wikipedia_style.svg', 'w', encoding='utf-8') as f:
    f.write(svg)

print('Saved to prefectures_wikipedia_style.svg')
