import geopandas as gpd
import pandas as pd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# Find duplicates on the same line (same name_en, same line_code)
# These are hub stations that got renamed to match an original — merge them
print("=== MERGING SAME-NAME STATIONS ON SAME LINE ===")

# For each duplicate pair, keep the one that's closer to the line intersection
# (usually the original) and remove the other
to_remove = []

for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    name_groups = line_st.groupby('name_en')
    
    for name, group in name_groups:
        if len(group) > 1:
            # Multiple stations with same name on same line
            # Keep the one with the lower sequence (usually the original)
            # Remove the others
            indices = list(group.index)
            keep = indices[0]  # keep first
            for idx in indices[1:]:
                to_remove.append(idx)
                sid = str(stations.at[idx, 'station_id']).strip()
                print(f"  REMOVE: {lc} {name} ({sid}) — keeping {str(stations.at[keep, 'station_id']).strip()}")

stations = stations.drop(to_remove).reset_index(drop=True)
print(f"\nRemoved {len(to_remove)} duplicate stations")

# Fix sequences
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    mask = stations['line_code'].astype(str).str.strip() == lc
    line_indices = stations[mask].sort_values('sequence').index
    for new_seq, idx in enumerate(line_indices, 1):
        stations.at[idx, 'sequence'] = new_seq

# Verify no more duplicates
print("\n=== FINAL DUPLICATE CHECK ===")
found = False
for lc in sorted(stations['line_code'].astype(str).str.strip().unique()):
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc]
    dups = line_st[line_st.duplicated(subset=['name_en'], keep=False)]
    if len(dups) > 0:
        found = True
        for _, row in dups.sort_values('name_en').iterrows():
            print(f"  {lc}: {row['name_en']} ({row['station_id']})")
if not found:
    print("  None!")

# Print hub summary
print("\n=== HUB STATIONS ===")
name_lines = {}
for _, row in stations.iterrows():
    name = str(row.get('name_en', ''))
    lc = str(row.get('line_code', '')).strip()
    if name not in name_lines:
        name_lines[name] = set()
    name_lines[name].add(lc)

hub_count = 0
for name, lcs in sorted(name_lines.items()):
    if len(lcs) >= 2:
        print(f"  {name}: {', '.join(sorted(lcs))}")
        hub_count += 1
print(f"Total hubs: {hub_count}")

print(f"\nTotal stations: {len(stations)}")
stations.to_file(path, driver='GPKG')
print("Saved")
