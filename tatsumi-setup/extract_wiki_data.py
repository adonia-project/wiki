import geopandas as gpd, pandas as pd, json, sys, os
sys.stdout.reconfigure(encoding='utf-8')

base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'

# === METRO ===
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
metro_data = {}
for line_code in sorted(metro['line_code'].unique()):
    subset = metro[metro['line_code'] == line_code].sort_values('sequence')
    stations = []
    for _, r in subset.iterrows():
        stations.append({
            'code': f"{line_code}{int(r['sequence']):02d}",
            'name_en': r['name_en'],
            'name_jp': r['name_jp'],
            'sequence': int(r['sequence']),
            'ward': r.get('ward', ''),
            'lat': r.geometry.y,
            'lon': r.geometry.x,
        })
    metro_data[line_code] = stations
    print(f"Metro {line_code}: {len(stations)} stations")

# === OR ===
or_gdf = gpd.read_file(base + r'\OR Railways\OR Stations v5c.gpkg', layer='OR Stations')
or_data = {}
for line_name in sorted(or_gdf['line_name'].unique()):
    subset = or_gdf[or_gdf['line_name'] == line_name].sort_values('sequence')
    line_code = subset['line_code'].iloc[0] if 'line_code' in subset.columns else ''
    stations = []
    for _, r in subset.iterrows():
        stations.append({
            'code': r.get('station_code', f"{line_code}{int(r['sequence']):02d}") if pd.notna(r.get('station_code')) else '',
            'name_en': r['name_en'],
            'name_jp': r.get('name_jp', ''),
            'sequence': int(r['sequence']) if pd.notna(r['sequence']) else 0,
            'municipality': r.get('municipality', ''),
            'prefecture': r.get('prefecture', ''),
            'is_hub': int(r.get('is_hub', 0)) if pd.notna(r.get('is_hub')) else 0,
            'hub_info': r.get('hub_info', ''),
            'lat': r.geometry.y,
            'lon': r.geometry.x,
        })
    or_data[line_name] = {'code': line_code, 'stations': stations}
    print(f"OR {line_code} ({line_name}): {len(stations)} stations")

# === PRIVATE ===
priv = gpd.read_file(base + r'\Non OR Railways of Okaiken\01_OKAMI PRIVATE RAILWAYS STATIONS.gpkg')
priv_data = {}
for line_name in sorted(priv['line_name'].unique()):
    subset = priv[priv['line_name'] == line_name].sort_values('sequence')
    line_code = subset['line_code'].iloc[0] if 'line_code' in subset.columns else ''
    stations = []
    for _, r in subset.iterrows():
        stations.append({
            'code': r.get('station_code', '') if pd.notna(r.get('station_code')) else '',
            'name_en': r['name_en'],
            'name_jp': r.get('name_jp', ''),
            'sequence': int(r['sequence']) if pd.notna(r['sequence']) else 0,
            'ward': r.get('ward', ''),
            'is_hub': int(r.get('is_hub', 0)) if pd.notna(r.get('is_hub')) else 0,
            'hub_info': r.get('hub_info', ''),
            'lat': r.geometry.y,
            'lon': r.geometry.x,
        })
    priv_data[line_name] = {'code': line_code, 'stations': stations}
    print(f"Private {line_code} ({line_name}): {len(stations)} stations")

# Save everything
import pandas as pd
output = {
    'metro': metro_data,
    'or': or_data,
    'private': priv_data,
}
out_path = r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json'
with open(out_path, 'w', encoding='utf-8') as f:
    json.dump(output, f, ensure_ascii=False, indent=2)
print(f"\nSaved to {out_path}")
print(f"Total: Metro {len(metro_data)} lines, OR {len(or_data)} lines, Private {len(priv_data)} lines")
