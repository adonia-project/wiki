import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
lines = gpd.read_file(path)

# The verification shows the line_id and Name/Color are still wrong for some lines
# Let me check current state carefully
print("=== CURRENT STATE ===")
for _, row in lines.iterrows():
    lc = str(row.get('letter code', '')).strip()
    print(f"  id={str(row['line_id']):2s}  {lc}  '{row['Name']}'  {row['line_color']}")

# Fix everything by letter code
canonical = {
    'M': ('Miyoshi Line', '#9370DB', '1'),
    'T': ('Tozai Line', '#f4a460', '2'),
    'A': ('Asahi Line', '#32cd32', '3'),
    'C': ('Chuo Line', '#009e60', '4'),
    'B': ('Nanboku Line', '#4169E1', '5'),
    'K': ('Tokuyama Line', '#910f91', '6'),
    'N': ('Nagata Line', '#ff0099', '7'),
    'I': ('Imaichi Line', '#d46f09', '8'),
    'S': ('Shitayanagi Line', '#ffd700', '9'),
    'D': ('Tedorigawa Line', '#663300', '10'),
    'H': ('Hitotsubashi Line', '#dc143c', '11'),
    'G': ('Tokushige Line', '#008080', '12'),
    'P': ('Nankō Port Town Line', '#71a7d8', '13'),
}

print("\n=== FIXING ===")
for idx, row in lines.iterrows():
    lc = str(row.get('letter code', '')).strip()
    if lc in canonical:
        name, color, line_id = canonical[lc]
        old_name = str(row.get('Name', '')).strip()
        old_color = str(row.get('line_color', '')).strip()
        old_id = str(row.get('line_id', '')).strip()
        
        changes = []
        if old_name != name:
            lines.at[idx, 'Name'] = name
            changes.append(f"name: '{old_name}'->'{name}'")
        if old_color != color:
            lines.at[idx, 'line_color'] = color
            changes.append(f"color: {old_color}->{color}")
        if old_id != line_id:
            lines.at[idx, 'line_id'] = line_id
            changes.append(f"id: {old_id}->{line_id}")
        
        if changes:
            print(f"  {lc}: {', '.join(changes)}")
        else:
            print(f"  {lc}: OK")

lines.to_file(path, driver='GPKG')
print("\nSaved.")

# Verify by reading back
print("\n=== VERIFIED ===")
lines2 = gpd.read_file(path)
for _, row in lines2.sort_values('line_id', key=lambda x: x.astype(int)).iterrows():
    lc = str(row.get('letter code', '')).strip()
    print(f"  id={str(row['line_id']):2s}  {lc}  '{row['Name']}'  {row['line_color']}")
