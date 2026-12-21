import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'
lines = gpd.read_file(path)

# Current state issues:
# T = "Tozai Line", color #4169E1 (Blue) — should be Orange #f4a460
# B = "Nanboku Line", color #f4a460 (Orange) — should be Blue #4169E1
# D = "Tokushige Line", color #008080 (Teal) — should be "Tedorigawa Line", Dark Brown #663300
# G = "Tedorigawa Line", color #663300 (Dark Brown) — should be "Tokushige Line", Teal #008080

# Also fix line_id ordering to match line numbers:
# M=1, T=2, A=3, C=4, B=5, K=6, N=7, I=8, S=9, D=10, H=11, G=12, P=13

# Canonical mapping: letter code -> (Name, line_color, line_id)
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

print("=== FIXING LINE DATA ===")
for idx, row in lines.iterrows():
    lc = str(row.get('letter code', '')).strip()
    if lc in canonical:
        name, color, line_id = canonical[lc]
        old_name = str(row.get('Name', '')).strip()
        old_color = str(row.get('line_color', '')).strip()
        old_id = str(row.get('line_id', '')).strip()
        
        changed = False
        if old_name != name:
            lines.at[idx, 'Name'] = name
            changed = True
        if old_color != color:
            lines.at[idx, 'line_color'] = color
            changed = True
        if old_id != line_id:
            lines.at[idx, 'line_id'] = line_id
            changed = True
        
        if changed:
            print(f"  {lc}: '{old_name}' -> '{name}', {old_color} -> {color}, id {old_id} -> {line_id}")
        else:
            print(f"  {lc}: OK")

# Also fix gauge for P line
for idx, row in lines.iterrows():
    lc = str(row.get('letter code', '')).strip()
    if lc == 'P':
        g = str(row.get('gauge', '')).strip()
        if 'AGT' not in g:
            lines.at[idx, 'gauge'] = 'AGT'
            print(f"  P: gauge -> AGT")

lines.to_file(path, driver='GPKG')
print("\nSaved.")

# Verify
print("\n=== VERIFICATION ===")
lines2 = gpd.read_file(path)
for _, row in lines2.sort_values('line_id').iterrows():
    lc = str(row.get('letter code', '')).strip()
    print(f"  id={row['line_id']:2s}  {lc}  {row['Name']:30s}  {row['line_color']:10s}  {row['gauge']}  {row['voltage']}")
