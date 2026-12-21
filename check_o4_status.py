# -*- coding: utf-8 -*-
import geopandas as gpd, sys
sys.stdout.reconfigure(encoding='utf-8')
p = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Highways of Okaiken.gpkg'
seg = gpd.read_file(p, layer='expressway_segments')
o4 = seg[seg['route_no'].astype(str).str.strip() == 'O-4']
print('O-4 status values:', o4['status'].value_counts().to_dict())
# gap segments = chain between Okami-Hokuto JCT and Kasaoka PA; check statuses by chain_seq range
gap = o4[(o4['chain_seq'] > 15) & (o4['chain_seq'] < 60)]
print('gap segment statuses:', gap['status'].value_counts().to_dict())
print('network-wide status:', seg['status'].value_counts().to_dict())
