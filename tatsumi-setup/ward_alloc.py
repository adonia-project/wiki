import geopandas as gpd
import json, sys
sys.stdout.reconfigure(encoding='utf-8')

stations = gpd.read_file(r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')

# Name-based overrides — checked first, highest priority
name_overrides = {
    # Suburbs
    'Yuyama Chuo': 'Yuyama', 'Higashi-Yuyama': 'Yuyama',
    'Nishi-Sugisawa': 'Sugisawa', 'Hon-Sugisawa': 'Sugisawa',
    'Iwaida': 'Iwaida',
    'Nishi-Masaki': 'Masaki', 'Masaki': 'Masaki',
    'Tobe Kaigan': 'Tobe', 'Tobe Honmachi': 'Tobe',
    'Tobe Museum': 'Tobe', 'Tobeguchi': 'Tobe',
    'Hojo Daigaku-mae': 'Hojo',
    'Tedori Chuo': 'Kume', 'Tedori Hasaki': 'Kume', 'Kita Tedori': 'Kume', 'Tedori Meimon': 'Kume',
    # Ward name matches
    'Sakura': 'Sakura',
    'Kanda Park': 'Kanda', 'Kandacho': 'Kanda',
    'Aoi (Gakushuin-mae)': 'Aoi',
    'Okami Chuo': 'Chuo',
    'Tama Center': 'Tama',
    'Nanko-guchi': 'Minato',
    'Mugishima': 'Chuo',
    'Miyoshi-Nagashima': 'Shinjuku',
    'Otemachi': 'Nagata',
    'Tatara': 'Tatara',
}

# Zones: ordered most specific first
zones = [
    # Suburbs - far edges
    (-99, -16.662, 0, 158.06, 'Yuyama'),
    (-99, -16.662, 158.06, 158.09, 'Sugisawa'),
    (-16.680, -16.660, 158.09, 158.12, 'Iwaida'),
    (-99, -16.780, 158.37, 99, 'Tobe'),
    (-99, -16.770, 158.39, 99, 'Masaki'),
    (-99, -16.830, 0, 99, 'Hojo'),
    (-16.900, -16.840, 0, 158.04, 'Yuyama'),
    (-16.900, -16.840, 158.04, 158.10, 'Iwagami'),
    (-16.880, -16.830, 158.10, 158.17, 'Asami'),
    (-16.860, -16.820, 158.14, 158.20, 'Takanoko'),
    (-16.850, -16.810, 158.08, 158.16, 'Gomyo'),
    # Inner wards — more specific first
    # Sakura
    (-16.690, -16.660, 158.09, 158.14, 'Sakura'),
    # Kanda
    (-16.710, -16.685, 158.10, 158.17, 'Kanda'),
    # Kita
    (-16.730, -16.705, 158.14, 158.20, 'Kita'),
    # Ueno
    (-16.725, -16.705, 158.19, 158.27, 'Ueno'),
    # Nishi
    (-16.770, -16.720, 158.14, 158.20, 'Nishi'),
    # Sugamo
    (-16.745, -16.715, 158.18, 158.22, 'Sugamo'),
    # Nagata
    (-16.745, -16.725, 158.21, 158.24, 'Nagata'),
    # Aoi
    (-16.750, -16.730, 158.22, 158.26, 'Aoi'),
    # Chuo
    (-16.760, -16.735, 158.23, 158.28, 'Chuo'),
    # Shinjuku
    (-16.770, -16.740, 158.25, 158.29, 'Shinjuku'),
    # Tama
    (-16.755, -16.735, 158.26, 158.30, 'Tama'),
    # Shibuya
    (-16.750, -16.725, 158.27, 158.31, 'Shibuya'),
    # Nakano
    (-16.760, -16.735, 158.28, 158.32, 'Nakano'),
    # Higashi
    (-16.770, -16.700, 158.29, 158.36, 'Higashi'),
    # Minato
    (-16.775, -16.725, 158.30, 158.36, 'Minato'),
    # Tatara
    (-16.785, -16.740, 158.31, 158.38, 'Tatara'),
    # Shinagawa
    (-16.810, -16.760, 158.32, 158.42, 'Shinagawa'),
    # Minami
    (-16.810, -16.760, 158.25, 158.38, 'Minami'),
    # Catch-all southern
    (-16.830, -16.780, 158.10, 158.42, 'Minami'),
    # Catch-all northern
    (-16.710, -16.690, 158.17, 158.22, 'Kita'),
]

def assign_ward(lat, lon, name_en):
    if name_en in name_overrides:
        return name_overrides[name_en]
    for lat_min, lat_max, lon_min, lon_max, ward in zones:
        if lat_min <= lat <= lat_max and lon_min <= lon <= lon_max:
            return ward
    return 'Unknown'

results = {}
for idx, row in stations.iterrows():
    lat, lon = row.geometry.y, row.geometry.x
    name = str(row['name_en'])
    ward = assign_ward(lat, lon, name)
    sid = str(row['station_id']) if row['station_id'] is not None else f"UNK_{idx}"
    results[sid] = {
        'name_en': name,
        'name_jp': str(row['name_jp']),
        'line_code': str(row['line_code']).strip(),
        'sequence': float(row['sequence']) if row['sequence'] is not None else None,
        'lat': round(lat, 5),
        'lon': round(lon, 5),
        'ward': ward,
    }

# Summary
ward_counts = {}
for s in results.values():
    w = s['ward']
    ward_counts[w] = ward_counts.get(w, 0) + 1

print("WARD ALLOCATION SUMMARY")
print("=" * 60)
for w, c in sorted(ward_counts.items(), key=lambda x: -x[1]):
    print(f"  {w}: {c}")

unknowns = [s for s in results.values() if s['ward'] == 'Unknown']
if unknowns:
    print(f"\nUNKNOWN ({len(unknowns)}):")
    for s in unknowns:
        print(f"  {s['line_code']}\t{s['name_en']}\tlat={s['lat']}\tlon={s['lon']}")

# Miyoshi Line
print("\nMIYOSHI LINE")
print("=" * 60)
m_stations = [(sid, s) for sid, s in results.items() if s['line_code'] == 'M']
m_stations.sort(key=lambda x: x[1]['sequence'] if x[1]['sequence'] else 0)
for sid, s in m_stations:
    print(f"  {sid}\t{s['name_en']}\t{s['ward']}")

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\ward_alloc.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print("\nSaved ward_alloc.json")
