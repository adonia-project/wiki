# -*- coding: utf-8 -*-
"""Rename the O-1's crossing structures in the master Highways of Okaiken GPKG:
Seto-Suzuka -> Sanzu-Kochi (Carl directive 2026-11-17: Seto & Suzuka prefectures are on the O-5;
the O-1's Okayama->Kochi crossing is the Sanzu-Kochi Link)."""
import geopandas as gpd, shutil, sys, io
sys.stdout.reconfigure(encoding='utf-8')

P = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Highways of Okaiken.gpkg'
BAK = P + '.bak_pre_sanzu_kochi_rename'
shutil.copyfile(P, BAK)
print('backup written:', BAK.split('\\')[-1])

# String renames (applied to relevant text columns in relevant layers)
SEG_RENAMES = {
    'Great Seto-Suzuka Bridge': 'Sanzu-Kochi Link Bridge',
    'Seto-Suzuka West Portal Tunnel': 'Sanzu-Kochi Link Tunnel',
    'Seto-Suzuka West Portal Bridge': 'Sanzu-Kochi West Portal Bridge',
    'Seto-Suzuka West Portal': 'Sanzu-Kochi West Portal',
    'Seto-Suzuka East Portal': 'Sanzu-Kochi East Portal',
}

import pyogrio
layers = [l[0] for l in pyogrio.list_layers(P)]
print('layers:', layers)

for layer in layers:
    gdf = gpd.read_file(P, layer=layer)
    cols = [c for c in gdf.columns if c != 'geometry']
    changed = 0
    for c in cols:
        if gdf[c].dtype == object:
            def rep(v):
                if not isinstance(v, str):
                    return v
                for old, new in SEG_RENAMES.items():
                    if old in v:
                        return v.replace(old, new)
                return v
            newvals = gdf[c].map(rep)
            diff = (newvals != gdf[c]).sum()
            if diff:
                gdf[c] = newvals
                changed += int(diff)
    if changed:
        # rewrite layer in place: write all layers to a temp gpkg then swap
        print(f'  {layer}: {changed} cell(s) to update')
        globals().setdefault('pending', {})[layer] = gdf
    else:
        print(f'  {layer}: no changes')

pending = globals().get('pending', {})
if pending:
    TMP = P + '.tmp_rename'
    import os
    if os.path.exists(TMP):
        os.remove(TMP)
    # write unchanged layers first, then updated ones
    for layer in layers:
        gdf = pending.get(layer, gpd.read_file(P, layer=layer))
        gdf.to_file(TMP, layer=layer, driver='GPKG')
    os.replace(TMP, P)
    print('GPKG rewritten with renames.')
else:
    print('Nothing to change?!')
