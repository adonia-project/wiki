"""Analyze SVG - find all element types and their attributes."""
import xml.etree.ElementTree as ET
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

tree = ET.parse('B:/02_GIT CONNECTED/wiki/prefectures_original.svg')
root = tree.getroot()

# Find all unique tags
tags = {}
for elem in root.iter():
    tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag
    if tag not in tags:
        tags[tag] = 0
    tags[tag] += 1

print("Element types:")
for tag, count in sorted(tags.items(), key=lambda x: -x[1]):
    print(f"  {tag}: {count}")

# Check for paths
for elem in root.iter():
    tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag
    if tag == 'path':
        d = elem.get('d', '')
        print(f"\nPath element: d length={len(d)}, d[:100]={d[:100]}")
        print(f"  fill={elem.get('fill','?')}, stroke={elem.get('stroke','?')}")
        break

# Check first few children of root
print("\nRoot children:")
for i, child in enumerate(root):
    tag = child.tag.split('}')[-1] if '}' in child.tag else child.tag
    print(f"  {i}: {tag}, attrib={child.attrib}")
    if i >= 10:
        print("  ... (truncated)")
        break
