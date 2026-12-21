import re

# Read the SVG
with open(r'B:\02_GIT CONNECTED\wiki\prefectures_wikipedia_style.svg', 'r', encoding='utf-8') as f:
    content = f.read()

# Parse all polygons
all_polys = re.findall(r'<polygon([^>]*)>', content)
poly_data = []
for i, p in enumerate(all_polys):
    points_match = re.search(r'points="([^"]*)"', p)
    if not points_match:
        continue
    pts_str = points_match.group(1)
    coords = pts_str.split()
    xs = []
    ys = []
    for j in range(0, len(coords)-1, 2):
        try:
            xs.append(float(coords[j]))
            ys.append(float(coords[j+1]))
        except:
            pass
    if xs and ys:
        cx = sum(xs) / len(xs)
        cy = sum(ys) / len(ys)
        poly_data.append({'cx': cx, 'cy': cy})

# Find min/max coordinates
all_x = [p['cx'] for p in poly_data]
all_y = [p['cy'] for p in poly_data]

print(f"SVG coordinate ranges:")
print(f"  X: {min(all_x):.1f} to {max(all_x):.1f}")
print(f"  Y: {min(all_y):.1f} to {max(all_y):.1f}")

# The SVG viewBox
svg_w = 2002.689
svg_h = 1782.483

# Image width
img_w = 850

scale = img_w / svg_w
print(f"\nScale factor: {scale:.4f}")

# Now let's check the Image label formula
# The template says: left = x*scale - 6, top = y*scale - 8
# But x and y in the template are NEGATIVE

# So if template has x=-669, y=-685:
# left = |-669| * scale - 6 = 669 * 0.4244 - 6 = 284 - 6 = 278
# top = |-685| * scale - 8 = 685 * 0.4244 - 8 = 291 - 8 = 283

# Let's check what SVG coordinates these correspond to
# left = svg_x * scale + 6  =>  svg_x = (left - 6) / scale
# top = svg_y * scale + 8   =>  svg_y = (top - 8) / scale

def label_to_svg(label_x, label_y):
    """Convert Image label x/y to SVG coordinates"""
    left = abs(label_x)
    top = abs(label_y)
    svg_x = (left - 6) / scale
    svg_y = (top - 8) / scale
    return (svg_x, svg_y)

# Test with Aomori old position
old_aomori = label_to_svg(-669, -685)
print(f"\nOld Aomori label (-669, -685) -> SVG {old_aomori}")

# Test with Aomori new position
new_aomori = label_to_svg(-532, -514)
print(f"New Aomori label (-532, -514) -> SVG {new_aomori}")

# Check the island zones
print(f"\nIsland zones (SVG coordinates):")
print(f"  Harujima: y < 600")
print(f"  Ishijima: y 600-1100")
print(f"  Yagikoshu: y > 1100")

# Check where old Aomori falls
print(f"\nOld Aomori SVG y={old_aomori[1]:.1f} -> ", end="")
if old_aomori[1] < 600:
    print("Harujima")
elif old_aomori[1] < 1100:
    print("Ishijima")
else:
    print("Yagikoshu")

# Check where new Aomori falls
print(f"New Aomori SVG y={new_aomori[1]:.1f} -> ", end="")
if new_aomori[1] < 600:
    print("Harujima")
elif new_aomori[1] < 1100:
    print("Ishijima")
else:
    print("Yagikoshu")
