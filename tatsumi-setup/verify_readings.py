import sys
sys.stdout.reconfigure(encoding='utf-8')

# All proposed kanji with their expected reading
# Format: (romaji, kanji, expected_reading, notes)
# I'll verify each by checking if the kanji characters can be read as the romaji

proposals = [
    # === Matched from other systems ===
    ('Aoi (Gakushuin-mae)', '葵（学習院前）', 'aoi (gakushuin-mae)', 'from Metro H/M — verified there'),
    ('Hon-Karasaki', '本唐崎', 'hon-karasaki', 'from Metro D — 本=hom/hon, 唐=kara, 崎=saki'),
    ('Konishi', '小西', 'konishi', 'from Metro S — 小=ko, 西=nishi'),
    ('Nishi-Sugisawa', '西杉沢', 'nishi-sugisawa', 'from Metro M — 西=nishi, 杉=sugi, 沢=sawa'),
    ('Takanohara', '高ノ原', 'takanohara', 'from Metro T — 高=taka, ノ=no, 原=hara'),
    ('Sana-no', '佐奈野', 'sana-no', 'from OR — 佐=sa, 奈=na, 野=no'),
    ('Fukushima Airport', '福島空港', 'fukushima kūkō', 'logical — 福=fuku, 島=shima, 空港=kūkō'),

    # === Real Japanese place names ===
    ('Asahikawa', '旭川', 'asahikawa', 'real city in Hokkaido — 旭=asahi, 川=kawa'),
    ('Atami', '熱海', 'atami', 'real city in Shizuoka — 熱=ata, 海=mi'),
    ('Atsugi', '厚木', 'atsugi', 'real city in Kanagawa — 厚=atsu, 木=gi/ki'),
    ('Hakata', '博多', 'hakata', 'real district in Fukuoka — 博=haka, 多=ta'),
    ('Hakusan', '白山', 'hakusan', 'real area — 白=haku, 山=san'),
    ('Hamamatsu', '浜松', 'hamamatsu', 'real city in Shizuoka — 浜=hama, 松=matsu'),
    ('Hisai', '久居', 'hisai', 'real city in Mie — 久=hi, 居=sai'),
    ('Joetsu', '上越', 'jōetsu', 'real city in Niigata — 上=jō, 越=etsu'),
    ('Joyo', '城陽', 'jōyō', 'real city in Kyoto — 城=jō, 陽=yō'),
    ('Kamo', '加茂', 'kamo', 'real city — 加=ka, 茂=mo'),
    ('Kanda', '神田', 'kanda', 'real area in Tokyo — 神=kan, 田=da'),
    ('Kanegasaki', '金ヶ崎', 'kanegasaki', 'real town in Iwate — 金=kane, ヶ=ga, 崎=saki'),
    ('Kasama', '笠間', 'kasama', 'real city in Ibaraki — 笠=kasa, 間=ma'),
    ('Kawachinagano', '河内長野', 'kawachinagano', 'real city in Osaka — 河内=kawachi, 長野=nagano'),
    ('Narita', '成田', 'narita', 'real city in Chiba — 成=nari, 田=ta'),
    ('Shirakawa', '白川', 'shirakawa', 'real city — 白=shira, 川=kawa'),
    ('Shizuoka', '静岡', 'shizuoka', 'real city — 静=shizu, 岡=oka'),
    ('Soka', '草加', 'sōka', 'real city in Saitama — 草=sō, 加=ka'),
    ('Takarazuka', '宝塚', 'takarazuka', 'real city in Hyogo — 宝=takara, 塚=zuka'),
    ('Tokoname', '常滑', 'tokoname', 'real city in Aichi — 常=toko, 滑=name'),
    ('Tsubame', '燕', 'tsubame', 'real city in Niigata — 燕=tsubame'),
    ('Ube', '宇部', 'ube', 'real city in Yamaguchi — 宇=u, 部=be'),
    ('Uozu', '魚津', 'uozu', 'real city in Toyama — 魚=uo, 津=tsu/zu'),
    ('Wajima', '輪島', 'wajima', 'real city in Ishikawa — 輪=wa, 島=jima'),
    ('Yamanashi', '山梨', 'yamanashi', 'real prefecture — 山=yama, 梨=nashi'),
    ('Yamato', '大和', 'yamato', 'real name — 大=yama, 和=to'),
    ('Yao', '八尾', 'yao', 'real city in Osaka — 八=ya, 尾=o'),

    # === Fictional names — proposed ===
    ('Asago', '朝郷', 'asago', '朝=asa, 郷=go — morning village'),
    ('Dogo Honmachi', '道後本町', 'dōgo honmachi', '道後=dōgo (real area in Matsuyama), 本町=honmachi'),
    ('Enoki-gawa', '榎川', 'enoki-gawa', '榎=enoki (hackberry tree), 川=kawa/gawa'),
    ('Fukuchi', '福地', 'fukuchi', '福=fuku, 地=chi/ji — fortunate place'),
    ('Gomyo', '御明', 'gomyō', '御=go, 明=myō — imperial light'),
    ('Hongan-ji', '本願寺', 'honganji', '本=hon, 願=gan, 寺=ji — real temple name'),
    ('Ichiba', '市場', 'ichiba', '市=ichi, 場=ba — marketplace'),
    ('Iwaida', '岩井田', 'iwaida', '岩=iwa, 井=i, 田=da — rock well field'),
    ('Kajiya Machi', '鍛冶屋町', 'kajiyamachi', '鍛冶屋=kajiya (blacksmith), 町=machi'),
    ('Kashiba', '香芝', 'kashiba', '香=ka, 芝=shiba — fragrant grass'),
    ('Kita Inoko-Machi', '北亥の子町', 'kita inoko-machi', '北=kita, 亥の子=inoko, 町=machi'),
    ('Kita-Mihata', '北三方', 'kita-mihata', '北=kita, 三=mi, 方=hata'),
    ('Matsubara Otemachi', '松原大手町', 'matsubara ōtemachi', '松原=matsubara, 大手=ōte, 町=machi'),
    ('Matsubaraguchi', '松原口', 'matsubaraguchi', '松原=matsubara, 口=guchi'),
    ('Mihata', '三方', 'mihata', '三=mi, 方=hata — three directions'),
    ('Mihata Okaido', '三方御街道', 'mihata okaidō', '三方=mihata, 御街道=okaidō (highway)'),
    ('Nagashima Nichome', '長島二丁目', 'nagashima nichōme', '長島=nagashima, 二丁目=nichōme'),
    ('Nakamura', '中村', 'nakamura', '中=naka, 村=mura — middle village'),
    ('Naze', '奈瀬', 'naze', '奈=na, 瀬=se/ze — real place in Amami'),
    ('Nishi-Kanda', '西神田', 'nishi-kanda', '西=nishi, 神田=kanda'),
    ('Nishi-Uonuma', '西魚沼', 'nishi-uonuma', '西=nishi, 魚沼=uonuma (real district)'),
    ('Nogata', '野田', 'nogata', '野=no, 田=ta/gata — field rice paddy'),
    ('OR Iwaida', '岡見岩井田', 'okami iwaida', '岡見=okami (same as 大紙), 岩井田=iwaida'),
    ('Oya', '大谷', 'ōya', '大=ō, 谷=ya — large valley'),
    ('Sadamatsu', '貞松', 'sadamatsu', '貞=sada, 松=matsu — loyal pine'),
    ('Sakaemachi', '栄町', 'sakaemachi', '栄=sakae, 町=machi — prosperity town'),
    ('Shingu', '新宮', 'shingu', '新=shin, 宮=gu — new shrine'),
    ('Tokuden-Nagashima', '徳電長島', 'tokuden nagashima', '徳電=tokuden, 長島=nagashima'),
    ('Toyohashi-ba', '豊橋場', 'toyohashi-ba', '豊橋=toyohashi, 場=ba'),
    ('Uonumacho', '魚沼町', 'uonuma-chō', '魚沼=uonuma, 町=chō'),
    ('Okami Chuo', '大紙中央', 'okami chūō', '大紙=okami, 中央=chūō'),
]

print(f"{'ROMAJI':30s} | {'KANJI':15s} | {'READING':25s} | STATUS")
print("-" * 100)

issues = []
for romaji, kanji, reading, notes in proposals:
    # Check for obvious mismatches
    status = 'OK'
    issue = ''

    # Long vowel checks (ō/ū vs o/u)
    if 'ō' in reading or 'ū' in reading:
        # Long vowels are fine in romanization but the romaji name might not have macrons
        romaji_clean = romaji.replace('ō', 'o').replace('ū', 'u').lower()
        reading_clean = reading.replace('ō', 'o').replace('ū', 'u').lower()
    else:
        romaji_clean = romaji.lower()
        reading_clean = reading.lower()

    # Check if reading matches romaji (ignoring hyphens, spaces, parens)
    r = romaji_clean.replace('-', '').replace(' ', '').replace('(', '').replace(')', '')
    d = reading_clean.replace('-', '').replace(' ', '').replace('(', '').replace(')', '')

    if r != d:
        status = '*** MISMATCH ***'
        issue = f'romaji="{r}" vs reading="{d}"'
        issues.append((romaji, kanji, issue))

    print(f"{romaji:30s} | {kanji:15s} | {reading:25s} | {status} {issue}")

print(f"\n{'='*60}")
if issues:
    print(f"  {len(issues)} ISSUES FOUND:")
    for romaji, kanji, issue in issues:
        print(f"    {romaji} → {kanji}: {issue}")
else:
    print("  All readings match romaji.")
