"""Analyze the Prefectures of Okaiken SVG structure."""
import xml.etree.ElementTree as ET
import sys, io, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

tree = ET.parse('B:/02_GIT CONNECTED/wiki/prefectures_original.svg')
root = tree.getroot()

ns = {'svg': 'http://www.w3.org/2000/svg'}

# Check for style elements
for elem in root.iter():
    tag = elem.tag.replace('{http://www.w3.org/2000/svg}', '')
    if tag == 'style':
        text = elem.text or ''
        print(f'CSS Style: {text[:1000]}')
        print()

# Find all groups
print("=== Groups ===")
for elem in root.iter():
    tag = elem.tag.replace('{http://www.w3.org/2000/svg}', '')
    if tag == 'g':
        eid = elem.get('id', 'no-id')
        eclass = elem.get('class', 'no-class')
        estyle = elem.get('style', 'no-style')
        efill = elem.get('fill', 'no-fill')
        estroke = elem.get('stroke', 'no-stroke')
        child_count = len(list(elem))
        print(f'Group: id={eid}, class={eclass}, fill={efill}, stroke={estroke}, children={child_count}')

# Find all polygon/path elements and their fill/stroke
print("\n=== Unique fill/stroke combinations ===")
combos = {}
for elem in root.iter():
    tag = elem.tag.replace('{http://www.w3.org/2000/svg}', '')
    if tag in ('polygon', 'path', 'rect'):
        efill = elem.get('fill', 'inherit')
        estroke = elem.get('stroke', 'inherit')
        estrokew = elem.get('stroke-width', 'inherit')
        eclass = elem.get('class', 'no-class')
        eid = elem.get('id', 'no-id')
        key = (efill, estroke, estrokew, eclass)
        if key not in combos:
            combos[key] = []
        combos[key].append(eid)

for key, ids in combos.items():
    efill, estroke, estrokew, eclass = key
    print(f'fill={efill}, stroke={estroke}, stroke-width={estrokew}, class={eclass} -> {len(ids)} elements, ids: {ids[:5]}')

# Count total elements
total = 0
for elem in root.iter():
    total += 1
print(f'\nTotal XML elements: {total}')
