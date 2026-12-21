import geopandas as gpd
import sys
import statistics
from shapely.geometry import LineString
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
lines_path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO.gpkg'

stations = gpd.read_file(path)
lines = gpd.read_file(lines_path)

line_codes = sorted([lc for lc in stations['line_code'].astype(str).str.strip().unique() if lc and lc not in ('None', 'nan')])

# Line name mapping (from old article + our analysis)
line_names = {
    'A': ('Asahi Line', '朝日線', 'A', 3, 'Lime Green'),
    'B': ('Nanboku Line', '南北線', 'B', 5, 'Blue'),
    'C': ('Chūō Line', '中央線', 'C', 4, 'Green'),
    'D': ('Tedorigawa Line', '手取川線', 'D', 10, 'Dark Brown'),
    'G': ('Tokushige Line', '徳重線', 'G', 12, 'Teal'),
    'H': ('Hitotsubashi Line', '一橋線', 'H', 11, 'Crimson'),
    'I': ('Imaichi Line', '今市線', 'I', 8, 'Light Brown'),
    'K': ('Tokuyama Line', '徳山線', 'K', 6, 'Purple'),
    'M': ('Miyoshi Line', '三好線', 'M', 1, 'Lavender'),
    'N': ('Nagata Line', '長田線', 'N', 7, 'Pink'),
    'P': ('Nankō Port Town Line', '南港ポートタウン線', 'P', 'New Tram', 'Light Blue'),
    'S': ('Shitayanagi Line', '下柳線', 'S', 9, 'Gold'),
    'T': ('Tozai Line', '東西線', 'T', 2, 'Orange'),
}

# Train classification
train_types = {
    'A': '8 cars',
    'B': '10 cars',
    'C': '5 cars',
    'D': '6 cars',
    'G': '10 cars',
    'H': '8 cars',
    'I': '5 cars',
    'K': '10 cars',
    'M': '8 cars',
    'N': '8 cars',
    'P': '4 cars (AGT)',
    'S': '6 cars',
    'T': '6 cars',
}

print("| Line | Name | Sanese | Code | Number | Color | Stations | Train | Length (km) | First → Last |")
print("|------|------|--------|------|--------|-------|----------|-------|-------------|--------------|")

total_stations = 0
total_length = 0

for lc in line_codes:
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc].sort_values('sequence')
    name, jp, code, num, color = line_names[lc]
    train = train_types[lc]
    
    # Calculate line length from geometry
    line_geom = lines[lines['letter code'].astype(str).str.strip() == lc]
    if len(line_geom) > 0:
        geom = line_geom.iloc[0].geometry
        # Approximate length: sum of segment lengths * 111km per degree
        coords = list(geom.coords)
        length_m = 0
        for i in range(len(coords)-1):
            dx = (coords[i+1][0] - coords[i][0]) * 111000
            dy = (coords[i+1][1] - coords[i][1]) * 111000
            length_m += (dx**2 + dy**2)**0.5
        length_km = length_m / 1000
    else:
        length_km = 0
    
    first = str(line_st.iloc[0].get('name_en', '')).strip()
    last = str(line_st.iloc[-1].get('name_en', '')).strip()
    
    total_stations += len(line_st)
    total_length += length_km
    
    print(f"| {code} | {name} | {jp} | {code} {num if isinstance(num, int) else num} | {num} | {color} | {len(line_st)} | {train} | {length_km:.1f} | {first} → {last} |")

print(f"\nTotal: {total_stations} stations, {total_length:.1f} km")

# Also print hub count per line
print(f"\n=== HUBS PER LINE ===")
for lc in line_codes:
    line_st = stations[stations['line_code'].astype(str).str.strip() == lc]
    hub_count = sum(1 for _, row in line_st.iterrows() if f'({lc})' in str(row.get('name_en', '')).strip())
    print(f"  Line {lc}: {hub_count} hubs")
