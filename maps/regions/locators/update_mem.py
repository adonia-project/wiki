import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MEM = r"C:\Users\Carl\.letta\agents\agent-f6a113c8-fff0-4942-9905-3d8ccc8b4250\memory"

entry = """
### Region locator maps + Infobox region fix (2026-10-20, revs 34051-34059)
- Generated 8 per-region locator maps (region highlighted in canon color, rest neutral #dfe2e4, flat fills, transparent bg, 300dpi PNG + SVG) from the misdeclared-CRS prefecture shapefile (set_crs epsg=3857). Scripts + outputs: `B:\\02_GIT CONNECTED\\wiki\\maps\\regions\\locators\\make_region_locators.py` (+push_locators.py). Nankai highlight = darker #8c9094 variant (canon #d0d0d0 invisible against grey base).
- Uploaded all 8 as `Location of {Region} region.png` and embedded in the 8 region articles (revs 34051-34058): infobox `| map =` now uses the per-region locator; the shared `Regions of Okaiken.svg` moved from the lead into the ==Geography== section.
- **BIG FIX - Template:Infobox region was rendering EMPTY since creation (rev 34025)**: TALOD's `Module:Infobox` `p.infobox` reads `frame:getParent().args`, i.e. the args of the *invoking* context - a raw `{{#invoke:Infobox|infobox|label1=...}}` inside a template gets the ARTICLE's params (name/map/...) and discards everything else. House fix: call the `{{Infobox|...}}` wrapper template (like Template:Infobox continent does) and build the image via `{{#invoke:InfoboxImage|InfoboxImage|image={{{map|}}}}}` (bare filename -> file link). Template fixed rev 34059; all 8 pages re-parsed: locator in infobox-image cell, 9 labels, overview map present, zero template leaks.
- LESSON: render-verify infoboxes for CONTENT (label count, img cell), not just absence of Lua errors/template leaks. Parse `images` prop uses underscores in filenames.
"""
p = MEM + r"\reference\wiki\push_log.md"
with open(p, "a", encoding="utf-8", newline="\n") as f:
    f.write(entry)
print("push_log appended, size:", __import__("os").path.getsize(p))
