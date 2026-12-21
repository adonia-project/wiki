import sys; sys.stdout.reconfigure(encoding='utf-8')
import geopandas as gpd
base = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names'
metro = gpd.read_file(base + r'\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg')
queries = ['Kachidoki','Tatsumi','Rokumanji','Tokushige','Takagawa','Yamabe','Asahimachi','Tamabyakudou','Nagatacho','Amatsumaramachi']
for q in queries:
    m = metro[metro['name_en'].str.contains(q, case=False, na=False)]
    if len(m) > 0:
        names = list(m['name_en'].unique())[:5]
        codes = list(m['line_code'].unique())[:5]
        print(f'{q}: names={names} codes={codes}')
    else:
        m2 = metro[metro['name_en'].str.contains(q[:4], case=False, na=False)]
        print(f'{q}: NOT FOUND. Similar: {list(m2["name_en"].unique())[:5]}')
