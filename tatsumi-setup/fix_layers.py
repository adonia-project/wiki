import geopandas as gpd
import sys
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

# Read both layers
for layer_name in ['Pkami Metro', '00_OKAMI METRO']:
    print(f"\n=== Layer: {layer_name} ===")
    gdf = gpd.read_file(path, layer=layer_name)
    for _, row in gdf.iterrows():
        lc = str(row.get('letter code', '')).strip()
        print(f"  id={str(row.get('line_id','')):2s}  {lc}  '{row.get('Name','')}'  {row.get('line_color','')}")

# The default layer is 'Pkami Metro' - that's where QGIS reads from
# We need to write to 'Pkami Metro' layer specifically
print("\n=== FIXING 'Pkami Metro' layer ===")
gdf = gpd.read_file(path, layer='Pkami Metro')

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

for idx, row in gdf.iterrows():
    lc = str(row.get('letter code', '')).strip()
    if lc in canonical:
        name, color, line_id = canonical[lc]
        old_name = str(row.get('Name', '')).strip()
        old_color = str(row.get('line_color', '')).strip()
        old_id = str(row.get('line_id', '')).strip()
        
        changes = []
        if old_name != name:
            gdf.at[idx, 'Name'] = name
            changes.append(f"name: '{old_name}'->'{name}'")
        if old_color != color:
            gdf.at[idx, 'line_color'] = color
            changes.append(f"color: {old_color}->{color}")
        if old_id != line_id:
            gdf.at[idx, 'line_id'] = line_id
            changes.append(f"id: {old_id}->{line_id}")
        
        if changes:
            print(f"  {lc}: {', '.join(changes)}")
        else:
            print(f"  {lc}: OK")

# Write back to the 'Pkami Metro' layer
gdf.to_file(path, layer='Pkami Metro', driver='GPKG')
print("\nSaved to 'Pkami Metro' layer.")

# Also fix '00_OKAMI METRO' layer
print("\n=== FIXING '00_OKAMI METRO' layer ===")
gdf2 = gpd.read_file(path, layer='00_OKAMI METRO')
for idx, row in gdf2.iterrows():
    lc = str(row.get('letter code', '')).strip()
    if lc in canonical:
        name, color, line_id = canonical[lc]
        old_name = str(row.get('Name', '')).strip()
        old_color = str(row.get('line_color', '')).strip()
        old_id = str(row.get('line_id', '')).strip()
        
        changes = []
        if old_name != name:
            gdf2.at[idx, 'Name'] = name
            changes.append(f"name: '{old_name}'->'{name}'")
        if old_color != color:
            gdf2.at[idx, 'line_color'] = color
            changes.append(f"color: {old_color}->{color}")
        if old_id != line_id:
            gdf2.at[idx, 'line_id'] = line_id
            changes.append(f"id: {old_id}->{line_id}")
        
        if changes:
            print(f"  {lc}: {', '.join(changes)}")
        else:
            print(f"  {lc}: OK")

gdf2.to_file(path, layer='00_OKAMI METRO', driver='GPKG')
print("\nSaved to '00_OKAMI METRO' layer.")

# Verify
print("\n=== VERIFIED (Pkami Metro) ===")
gdf3 = gpd.read_file(path, layer='Pkami Metro')
for _, row in gdf3.sort_values('line_id', key=lambda x: x.astype(int)).iterrows():
    lc = str(row.get('letter code', '')).strip()
    print(f"  id={str(row['line_id']):2s}  {lc}  '{row['Name']}'  {row['line_color']}")
