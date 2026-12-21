import geopandas as gpd
import sys
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)

# 1. Check which M line stations have kanji, which don't
print("=== M LINE KANJI CHECK ===")
m_stations = stations[stations['line_code'].astype(str).str.strip() == 'M'].sort_values('sequence')
for _, row in m_stations.iterrows():
    sid = str(row['station_id']).strip()
    name_en = str(row.get('name_en', '')).strip()
    name_jp = str(row.get('name_jp', '')).strip() if 'name_jp' in row else ''
    if name_jp in ('None', '', 'nan'):
        print(f"  {sid}  {name_en:50s}  NO KANJI")
    else:
        print(f"  {sid}  {name_en:50s}  {name_jp}")

# 2. Check distance between Rokumanji and Tokuyama Hondori
print(f"\n=== ROKUMANJI TO TOKUYAMA HONJORI ===")
# M line: M30 Rokumanji (M), M29 Tokuyama Hondori (M)
# T line: check for Rokumanji and Tokuyama Hondori
for _, row in m_stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'Rokumanji' in name or 'Tokuyama' in name:
        print(f"  M: {row['station_id']} '{name}' ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

t_stations = stations[stations['line_code'].astype(str).str.strip() == 'T'].sort_values('sequence')
for _, row in t_stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'Rokumanji' in name or 'Tokuyama' in name:
        print(f"  T: {row['station_id']} '{name}' ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Calculate distances on M line
m_rokumanji = m_stations[m_stations['name_en'].str.strip().str.contains('Rokumanji')]
m_tokuyama = m_stations[m_stations['name_en'].str.strip().str.contains('Tokuyama')]
if len(m_rokumanji) > 0 and len(m_tokuyama) > 0:
    m_rok = m_rokumanji.iloc[0]
    m_tok = m_tokuyama.iloc[0]
    dx = m_rok.geometry.x - m_tok.geometry.x
    dy = m_rok.geometry.y - m_tok.geometry.y
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    print(f"\n  M line: {m_tok['name_en']} (seq {m_tok['sequence']}) -> {m_rok['name_en']} (seq {m_rok['sequence']})")
    print(f"  Distance: {dist_m:.0f}m")

# Check what's between them on M line
print(f"\n  M line stations between Tokuyama Hondori and Rokumanji:")
seq_tok = int(m_tok['sequence'])
seq_rok = int(m_rok['sequence'])
for _, row in m_stations.iterrows():
    seq = int(row['sequence'])
    if seq_tok <= seq <= seq_rok:
        print(f"    {row['station_id']} seq{seq} '{row['name_en']}' ({row.geometry.y:.5f}, {row.geometry.x:.5f})")

# Check on T line
t_rokumanji = t_stations[t_stations['name_en'].str.strip().str.contains('Rokumanji')]
t_tokuyama = t_stations[t_stations['name_en'].str.strip().str.contains('Tokuyama')]
if len(t_rokumanji) > 0 and len(t_tokuyama) > 0:
    t_rok = t_rokumanji.iloc[0]
    t_tok = t_tokuyama.iloc[0]
    dx = t_rok.geometry.x - t_tok.geometry.x
    dy = t_rok.geometry.y - t_tok.geometry.y
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    print(f"\n  T line: {t_tok['name_en']} (seq {t_tok['sequence']}) -> {t_rok['name_en']} (seq {t_rok['sequence']})")
    print(f"  Distance: {dist_m:.0f}m")
    
    # Check what's between them on T line
    print(f"\n  T line stations between Tokuyama Hondori and Rokumanji:")
    seq_tok = int(t_tok['sequence'])
    seq_rok = int(t_rok['sequence'])
    for _, row in t_stations.iterrows():
        seq = int(row['sequence'])
        if seq_tok <= seq <= seq_rok:
            print(f"    {row['station_id']} seq{seq} '{row['name_en']}' ({row.geometry.y:.5f}, {row.geometry.x:.5f})")
    
    # Spacing between all stations in this section
    print(f"\n  T line spacing in this section:")
    section = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in t_stations.iterrows() if seq_tok <= int(row['sequence']) <= seq_rok]
    for i in range(len(section)-1):
        dx = section[i+1][0] - section[i][0]
        dy = section[i+1][1] - section[i][1]
        dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
        print(f"    {section[i][3]} {section[i][2]} -> {section[i+1][3]} {section[i+1][2]}: {dist_m:.0f}m")

# Also check M line spacing in this section
print(f"\n  M line spacing in this section:")
m_section = [(row.geometry.x, row.geometry.y, row['name_en'], row['station_id']) for _, row in m_stations.iterrows() if int(m_tok['sequence']) <= int(row['sequence']) <= int(m_rok['sequence'])]
for i in range(len(m_section)-1):
    dx = m_section[i+1][0] - m_section[i][0]
    dy = m_section[i+1][1] - m_section[i][1]
    dist_m = ((dx*111000)**2 + (dy*111000)**2)**0.5
    print(f"    {m_section[i][3]} {m_section[i][2]} -> {m_section[i+1][3]} {m_section[i+1][2]}: {dist_m:.0f}m")

# Check if there's already a Minami Rokumanji station
print(f"\n=== EXISTING MINAMI ROKUMANJI? ===")
for _, row in stations.iterrows():
    name = str(row.get('name_en', '')).strip()
    if 'Minami Rokumanji' in name or 'Minami-Rokumanji' in name:
        print(f"  {row['station_id']} '{name}' line={row['line_code']}")
if not any('Minami Rokumanji' in str(row.get('name_en', '')).strip() for _, row in stations.iterrows()):
    print("  None found")
