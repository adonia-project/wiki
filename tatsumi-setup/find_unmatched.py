import json, sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\tatsumi-setup\all_station_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

proposed_keys = {
    'Aoi (Gakushuin-mae)', 'Hon-Karasaki', 'Konishi', 'Nishi-Sugisawa', 'Takanohara',
    'Sana-no', 'Fukushima Airport', 'Asahikawa', 'Atami', 'Atsugi', 'Hakata', 'Hakusan',
    'Hamamatsu', 'Hisai', 'Joetsu', 'Joyo', 'Kamo', 'Kanda', 'Kanegasaki', 'Kasama',
    'Kawachinagano', 'Narita', 'Shirakawa', 'Shizuoka', 'Soka', 'Takarazuka', 'Tokoname',
    'Tsubame', 'Ube', 'Uozu', 'Wajima', 'Yamanashi', 'Yamato', 'Yao',
    'Asago', 'Dogo Honmachi', 'Enoki-gawa', 'Fukuchi', 'Gomyo', 'Hongan-ji', 'Ichiba',
    'Iwaida', 'Kajiya Machi', 'Kashiba', 'Kita Inoko-Machi', 'Kita-Mihata',
    'Matsubara Otemachi', 'Matsubaraguchi', 'Mihata', 'Mihata Okaido',
    'Nagashima Nichome', 'Nakamura', 'Naze', 'Nishi-Kanda', 'Nishi-Uonuma',
    'Nogata', 'OR Iwaida', 'Oya', 'Sadamatsu', 'Sakaemachi', 'Shingu',
    'Tokuden-Nagashima', 'Toyohashi-ba', 'Uonumacho', 'Okami Chuo', 'Sana-no',
}

for name, ld in data['private'].items():
    for s in ld['stations']:
        jp = s.get('name_jp', '')
        if not jp or jp == 'None' or jp == '':
            if s['name_en'] not in proposed_keys:
                print(f"  UNMATCHED: {s['name_en']} — {name} — seq {s.get('sequence')}")
