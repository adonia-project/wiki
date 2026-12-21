# -*- coding: utf-8 -*-
import json, io, sys
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(io.open(r'B:\02_GIT CONNECTED\wiki\crossing_facts.json', encoding='utf-8'))
print('=== unique strait bridge names (km, routes, status) ===')
for r in d['strait_bridges_by_name']:
    print('  %s: %.2f km | %s | %s' % (r['structure_name'], float(r['km']), r['routes'], r['status']))
