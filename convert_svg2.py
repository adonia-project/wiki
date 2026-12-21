"""Convert SVG to Wikipedia-style using proper XML manipulation."""
import xml.etree.ElementTree as ET
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Register SVG namespace to preserve it on output
ET.register_namespace('', 'http://www.w3.org/2000/svg')

tree = ET.parse('B:/02_GIT CONNECTED/wiki/prefectures_original.svg')
root = tree.getroot()

ns = 'http://www.w3.org/2000/svg'

# 1. Add blue background rect as first child
bg_rect = ET.SubElement(root, '{%s}rect' % ns)
bg_rect.set('width', '2002.689')
bg_rect.set('height', '1782.483')
bg_rect.set('fill', '#c0d8ef')  # Wikipedia sea blue
# Move it to be the first child (after svg tag)
root.remove(bg_rect)
root.insert(0, bg_rect)

# 2. Change all polygon styles
count = 0
for elem in root.iter('{%s}polygon' % ns):
    if elem.get('fill') == '#d8d8d8':
        elem.set('fill', '#ffffff')  # White land
    if elem.get('stroke') == '#000':
        elem.set('stroke', '#aaaaaa')  # Thin grey boundaries
    if elem.get('stroke-width') == '1.75':
        elem.set('stroke-width', '0.75')  # Thinner
    count += 1

print(f'Modified {count} polygons')

# Write with proper XML declaration
tree.write('B:/02_GIT CONNECTED/wiki/prefectures_wikipedia_style.svg',
           xml_declaration=True, encoding='UTF-8')

# Verify it's valid XML
try:
    ET.parse('B:/02_GIT CONNECTED/wiki/prefectures_wikipedia_style.svg')
    print('SVG is valid XML!')
except ET.ParseError as e:
    print(f'SVG is INVALID: {e}')

# Check file size
import os
size = os.path.getsize('B:/02_GIT CONNECTED/wiki/prefectures_wikipedia_style.svg')
print(f'File size: {size} bytes')
