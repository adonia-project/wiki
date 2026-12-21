import geopandas as gpd, sys, math
sys.stdout.reconfigure(encoding='utf-8')
base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
iline = metro[metro['line_code'] == 'I'].sort_values('sequence')
for _, r in iline.iterrows():
    seq = int(r['sequence'])
    name = r['name_en']
    lat = r.geometry.y
    lon = r.geometry.x
    print(f'  I{seq:02d}  {name:<30s}  ({lat:.4f}, {lon:.4f})')

i20 = iline[iline['sequence']==20].iloc[0]
i21 = iline[iline['sequence']==21].iloc[0]
dx=(i20.geometry.x-i21.geometry.x)*106.5
dy=(i20.geometry.y-i21.geometry.y)*111.0
d = math.sqrt(dx*dx+dy*dy)
print(f'\nI20 vs I21 distance: {d:.1f}km')
