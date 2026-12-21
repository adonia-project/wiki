# -*- coding: utf-8 -*-
import json, io, sys
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(io.open(r'B:\02_GIT CONNECTED\wiki\expressway_link_audit.json', encoding='utf-8'))
print('== ALL missing bridges/tunnels/crossings (85) ==')
for t in d['categories']['Bridges/tunnels/crossings']:
    print('  ', t)
print()
print('== Missing institutions (7) ==')
for t in d['categories']['Institutions/operators']:
    print('  ', t)
print()
probe = ['Okami Bay Aqua-Line', 'Shiogami Bridge System', 'Oka-Pass',
         'Okaiken Strait Crossing & Marine Highway Authority', 'Minatojima Tunnel',
         'F-1 Expressway', 'F-13 Expressway', 'Okaiken Highway Public Corporation',
         'Harujima Shinkansen', 'Road signs in Okaiken', 'Shiogamishima Strait Bridge',
         'Sanzu-Kochi Link Bridge', 'Sanzu-Kochi Link Tunnel', 'Urayasu Undersea Tunnel',
         'Urayasu-Tajima Kaikyo Bridge', 'Suzuka Kaikyo Bridge', 'Tosa Kaikyo Bridge',
         'Kaisaki Island', 'Toyozawa-Kita JCT', 'Otemachi']
print('== Probe: which majors are RED ==')
for t in probe:
    status = 'RED' if t in d['missing'] else 'exists'
    print('  ' + t + ': ' + status)
