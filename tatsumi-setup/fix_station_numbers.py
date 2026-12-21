#!/usr/bin/env python3
"""
Fix station numbering in MediaWiki article files.

Replaces plain numbers (1, 2, 3...) in station table first columns
with letter-coded numbers (M01, M02, M03... etc.) matching the
main article's format.

Supports two table formats:
  Format A: Number on its own line (e.g., "| 1" or "|1")
  Format B: Number at start of a multi-column row (e.g., "| 1 || Station || ...")
"""

import re
import sys
import os

sys.stdout.reconfigure(encoding='utf-8')

ARTICLES_DIR = r"B:\02_GIT CONNECTED\wiki\articles"

FILES = {
    "Miyoshi Line.mediawiki": "M",
    "Tozai Line (Okami).mediawiki": "T",
    "Asahi Line.mediawiki": "A",
    "Chūō Line (Okami).mediawiki": "C",
    "Nanboku Line (Okami).mediawiki": "B",
    "Tokuyama Line (Okami Metro).mediawiki": "K",
    "Nagata Line.mediawiki": "N",
    "Imaichi Line.mediawiki": "I",
    "Shitayanagi Line.mediawiki": "S",
    "Tedorigawa Line.mediawiki": "D",
    "Hitotsubashi Line.mediawiki": "H",
    "Tokushige Line.mediawiki": "G",
    "Nankō Port Town Line.mediawiki": "P",
}


def fix_station_numbers(filename, letter):
    """Fix station numbers in a single file."""
    filepath = os.path.join(ARTICLES_DIR, filename)

    if not os.path.exists(filepath):
        print(f"  ERROR: File not found: {filepath}")
        return

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    lines = content.split("\n")

    in_wikitable = False
    changes = 0
    new_lines = []

    for line in lines:
        # Detect start of a wikitable block
        if '{| class="wikitable' in line:
            in_wikitable = True
            new_lines.append(line)
            continue

        # Detect end of a wikitable block
        if in_wikitable and line.strip() == "|}":
            in_wikitable = False
            new_lines.append(line)
            continue

        if in_wikitable:
            # Format A: line is just "| <number>" or "|<number>"
            # e.g., "| 1" or "|1"
            match_a = re.match(r"^(\| ?)(\d+)$", line)
            if match_a:
                prefix = match_a.group(1)  # "| " or "|"
                num = int(match_a.group(2))
                coded = f"{letter}{num:02d}"
                new_lines.append(f"{prefix}{coded}")
                changes += 1
                continue

            # Format B: line starts with "| <number> ||" or "|<number> ||"
            # e.g., "| 1 || Kume Chuo || ..." or "|1 || Kita || ..."
            match_b = re.match(r"^(\| ?)(\d+)( \|\|)", line)
            if match_b:
                prefix = match_b.group(1)  # "| " or "|"
                num = int(match_b.group(2))
                separator = match_b.group(3)  # " ||"
                rest_of_line = line[match_b.end():]
                coded = f"{letter}{num:02d}"
                new_lines.append(f"{prefix}{coded}{separator}{rest_of_line}")
                changes += 1
                continue

        new_lines.append(line)

    new_content = "\n".join(new_lines)

    if changes > 0:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(new_content)
        print(f"  Fixed {changes} station numbers in {filename}")
    else:
        print(f"  WARNING: No station numbers found in {filename}!")


def main():
    print("=" * 60)
    print("Fix Station Numbers Script")
    print("=" * 60)

    for filename, letter in FILES.items():
        print(f"\nProcessing {filename} (letter: {letter})...")
        fix_station_numbers(filename, letter)

    print("\n" + "=" * 60)
    print("Done!")
    print("=" * 60)


if __name__ == "__main__":
    main()
