import geopandas as gpd
import sys, re
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')

path = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\04_MAPS\Train Line Names\Non OR Railways of Okaiken\00_OKAMI METRO STATIOND.gpkg'
stations = gpd.read_file(path)
stations = stations.sort_values(['line_code', 'sequence'])

# Known kanji readings for common elements
# This helps us check if the English name matches the kanji meaning
KANJI_READINGS = {
    # Directions
    '東': 'Higashi/East', '西': 'Nishi/West', '南': 'Minami/South', '北': 'Kita/North',
    '中央': 'Chuo/Central', '本': 'Hon/Main',
    # Common suffixes
    '町': 'cho/machi (town)', '駅': 'eki (station)', '前': 'mae (before)',
    '公園': 'koen (park)', '大学': 'daigaku (university)', '空港': 'kuko (airport)',
    '橋': 'bashi/hashi (bridge)', '川': 'kawa/gawa (river)', '山': 'yama/san (mountain)',
    '海': 'umi/kai (sea)', '港': 'minato (port)', '島': 'shima/jima (island)',
    '寺': 'ji/tera (temple)', '神社': 'jinja (shrine)', '公': 'ko (public)',
    '入口': 'iriguchi (entrance)', '出口': 'deguchi (exit)', '前': 'mae (in front of)',
    '博物館': 'hakubutsukan (museum)', '競技場': 'kyogijo (stadium)',
    '体育館': 'taiikukan (gymnasium)', '市役所': 'shiyakusho (city hall)',
    '国会': 'kokkai (diet/parliament)', 'ターミナル': 'terminal',
    'センター': 'center', '新': 'shin (new)', '大': 'dai/o (big/great)',
    '中': 'naka (middle)', '口': 'guchi/kuchi (mouth/entrance)',
    '北口': 'kitaguchi (north exit)', '南口': 'minamiguchi (south exit)',
    '東口': 'higashiguchi (east exit)', '西口': 'nishiguchi (west exit)',
    '池': 'ike (pond)', '池': 'ike (pond)', '崎': 'saki/zaki (cape)',
    '原': 'hara/bara (field)', '野': 'no (field)', '谷': 'ya/tani (valley)',
    '岡': 'oka (hill)', '田': 'da/ta (field)', '松': 'matsu (pine)',
    '林': 'hayashi (forest)', '森': 'mori (forest)', '木': 'ki (tree)',
    '花': 'hana (flower)', '桜': 'sakura (cherry)', '梅': 'ume (plum)',
    '竹': 'take (bamboo)', '柳': 'yanagi (willow)', '椿': 'tsubaki (camellia)',
    '栄': 'sakae (prosperity)', '光': 'hikari (light)', '日': 'hi (sun)',
    '月': 'tsuki (moon)', '星': 'hoshi (star)', '天': 'ten (heaven)',
    '龍': 'ryu (dragon)', '鳳': 'otori (phoenix)', '亀': 'kame (turtle)',
    '鶴': 'tsuru (crane)', '鷹': 'taka (hawk)', '鷲': 'washi (eagle)',
    '宮': 'miya (shrine)', '城': 'jo (castle)', '門': 'mon/kado (gate)',
    '通': 'dori (street)', '道': 'do/michi (road)', '線': 'sen (line)',
    '公園': 'koen (park)', '記念': 'kinen (memorial)',
    '温泉': 'onsen (hot spring)', '浜': 'hama (beach)', '浜辺': 'hamabe (beach)',
    '砂': 'suna (sand)', '岩': 'iwa (rock)', '石': 'ishi (stone)',
    '金': 'kin/ko (gold)', '銀': 'gin (silver)', '銅': 'do (copper)',
    '鉄': 'tetsu (iron)', '鋼': 'ko (steel)', '白': 'shiro (white)',
    '黒': 'kuro (black)', '赤': 'aka (red)', '青': 'ao (blue)',
    '緑': 'midori (green)', '黄': 'ki (yellow)', '紫': 'murasaki (purple)',
    '南': 'minami (south)', '北': 'kita (north)', '東': 'higashi (east)', '西': 'nishi (west)',
    '上': 'kami (upper)', '下': 'shimo (lower)', '中': 'naka (middle)',
    '前': 'mae (front)', '後': 'ushi (back)', '新': 'shin (new)', '旧': 'kyu (old)',
    '大': 'dai/o (big)', '小': 'ko (small)', '長': 'naga/o (long)',
    '高': 'taka (tall)', '低': 'tei (low)', '広': 'hiro (wide)',
    '丸': 'maru (round)', '方': 'kata (direction)',
    '一': 'ichi (one)', '二': 'ni (two)', '三': 'san (three)',
    '四': 'shi/yo (four)', '五': 'go (five)', '六': 'roku (six)',
    '七': 'nana/shichi (seven)', '八': 'hachi (eight)', '九': 'kyu (nine)',
    '十': 'ju (ten)',
    '丁目': 'chome (block)', '番町': 'bancho (numbered town)',
    '学校': 'gakko (school)', '学院': 'gakuin (academy)',
    '病院': 'byoin (hospital)', '警察': 'keisatsu (police)',
    '消防': 'shobo (fire)', '郵便': 'yubin (post office)',
    '銀行': 'ginko (bank)', '会社': 'kaisha (company)',
    '工場': 'kojo (factory)', '市場': 'ichiba (market)',
    '商店': 'shoten (shop)', '百貨': 'hyakka (department store)',
    'ホテル': 'hotel', 'スパ': 'spa', 'ワールド': 'world',
    '公園': 'park', '動物園': 'zoo', '植物園': 'botanical garden',
    '海岸': 'kaigan (coast)', '海水': 'kaisui (seawater)',
    '岬': 'misaki (cape)', '礁': 'sho (reef)', '瀬': 'se (shallows)',
    '瀬戸': 'seto (strait)', '灘': 'nada (sea/open sea)',
    '湾': 'wan (bay)', '浦': 'ura (cove)', '浜': 'hama (beach)',
    '湖': 'ko (lake)', '沼': 'numa (swamp)', '沢': 'sawa/zawa (swamp/marsh)',
    '谷': 'ya/tani (valley)', '峠': 'toge (pass)', '峯': 'mine (peak)',
    '岳': 'dake (peak)', '山': 'yama/san (mountain)',
    '台': 'dai (terrace)', '丘': 'oka (hill)', '坂': 'saka (slope)',
    '平': 'taira/hira (flat)', '野': 'no (field)', '原': 'hara/bara (field)',
    '牧': 'maki (pasture)', '田': 'da/ta (rice field)', '畑': 'hatake (field)',
    '村': 'mura (village)', '里': 'sato (village)', '郷': 'go/sato (hometown)',
    '町': 'cho/machi (town)', '市': 'shi (city)', '区': 'ku (ward)',
    '府': 'fu (prefecture)', '県': 'ken (prefecture)', '道': 'do (prefecture)',
    '国': 'kuni (country)', '界': 'kai (boundary)',
    '記念': 'kinen (memorial)', '記念碑': 'kinenhi (monument)',
    '塔': 'to (tower)', '閣': 'kaku (tower)', '殿': 'dono (hall)',
    '苑': 'en (garden)', '園': 'en (park/garden)', '庭': 'niwa (garden)',
    '茶': 'cha (tea)', '酒': 'sake (alcohol)', '米': 'kome/yone (rice)',
    '麦': 'mugi (wheat/barley)', '茶': 'cha (tea)', '果': 'ka (fruit)',
    '林': 'hayashi (woods)', '原': 'hara (field)', '野': 'no (field)',
}

# Build a reverse lookup: English keyword -> expected kanji
# This is a heuristic check — we look for common patterns

issues = []

print("=== BIG STATION NAME AUDIT: 412 STATIONS ===\n")
print(f"{'LC':3s} {'Seq':4s} {'English Name':45s} {'Kanji':20s} {'Ward':15s} {'Issue'}")
print("-" * 140)

for _, row in stations.iterrows():
    lc = str(row.get('line_code', '')).strip()
    seq = int(row.get('sequence', 0))
    name = str(row.get('name_en', '')).strip()
    jp = str(row.get('name_jp', '')).strip()
    ward = str(row.get('ward', '')).strip()
    
    issue = ''
    
    # 1. Check for empty names
    if not name or name == 'None':
        issue = 'EMPTY ENGLISH NAME'
        issues.append((lc, seq, name, jp, ward, issue))
    
    if not jp or jp == 'None':
        issue = 'EMPTY KANJI'
        issues.append((lc, seq, name, jp, ward, issue))
    
    # 2. Check for romaji in kanji field
    for ch in jp:
        if ch.isalpha() and ord(ch) < 0x3000 and ch not in 'ー・（）()':
            if ch not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ':
                continue
            issue = f'ROMAJI IN KANJI: {ch}'
            issues.append((lc, seq, name, jp, ward, issue))
            break
    
    # 3. Check for common English-Japanese mismatches
    # Airport should have 空港
    if 'Airport' in name and '空港' not in jp:
        issue = 'AIRPORT mismatch'
        issues.append((lc, seq, name, jp, ward, issue))
    
    # Terminal should have ターミナル
    if 'Terminal' in name and 'ターミナル' not in jp:
        issue = 'TERMINAL mismatch'
        issues.append((lc, seq, name, jp, ward, issue))
    
    # University/Daigaku should have 大学
    if ('Daigaku' in name or 'University' in name) and '大学' not in jp:
        issue = 'UNIVERSITY mismatch'
        issues.append((lc, seq, name, jp, ward, issue))
    
    # Center should have センター or 中央
    if 'Center' in name and 'センター' not in jp and '中央' not in jp:
        issue = 'CENTER mismatch'
        issues.append((lc, seq, name, jp, ward, issue))
    
    # Park should have 公園
    if 'Park' in name and '公園' not in jp:
        issue = 'PARK mismatch'
        issues.append((lc, seq, name, jp, ward, issue))
    
    # Museum should have 博物館
    if 'Museum' in name and '博物館' not in jp:
        issue = 'MUSEUM mismatch'
        issues.append((lc, seq, name, jp, ward, issue))
    
    # City Hall should have 市役所
    if 'City Hall' in name and '市役所' not in jp:
        issue = 'CITY HALL mismatch'
        issues.append((lc, seq, name, jp, ward, issue))
    
    # National Diet should have 国会
    if 'National Diet' in name and '国会' not in jp:
        issue = 'DIET mismatch'
        issues.append((lc, seq, name, jp, ward, issue))
    
    # Stadium/taiikukan should have 体育館 or 競技場
    if ('taiikukan' in name.lower() or 'Stadium' in name) and '体育館' not in jp and '競技場' not in jp:
        issue = 'STADIUM mismatch'
        issues.append((lc, seq, name, jp, ward, issue))
    
    # Academy/Gakuin should have 学院
    if 'Gakuin' in name and '学院' not in jp:
        issue = 'ACADEMY mismatch'
        issues.append((lc, seq, name, jp, ward, issue))
    
    # School should have 学校
    if 'School' in name and '学校' not in jp:
        issue = 'SCHOOL mismatch'
        issues.append((lc, seq, name, jp, ward, issue))
    
    # Onsen should have 温泉
    if 'onsen' in name.lower() and '温泉' not in jp:
        issue = 'ONSEN mismatch'
        issues.append((lc, seq, name, jp, ward, issue))
    
    # Coast/Kaigan should have 海岸
    if 'Kaigan' in name and '海岸' not in jp:
        issue = 'COAST mismatch'
        issues.append((lc, seq, name, jp, ward, issue))
    
    # Bridge/Bashi/kyo should have 橋
    if ('Bashi' in name or 'kyo' in name.lower()) and '橋' not in jp:
        issue = 'BRIDGE mismatch'
        issues.append((lc, seq, name, jp, ward, issue))
    
    # River/gawa should have 川
    if 'gawa' in name.lower() and '川' not in jp:
        issue = 'RIVER mismatch'
        issues.append((lc, seq, name, jp, ward, issue))
    
    # Mountain/yama should have 山
    if 'yama' in name.lower() and '山' not in jp:
        issue = 'MOUNTAIN mismatch'
        issues.append((lc, seq, name, jp, ward, issue))
    
    # Cho/machi should have 町
    if ('cho' in name.lower() or 'machi' in name.lower()) and '町' not in jp:
        # Be careful — some names end in -cho but the kanji might use a different form
        # Only flag if it's clearly a town name
        if name.endswith('cho') or name.endswith('machi') or name.endswith('cho (') or 'cho (' in name:
            issue = 'TOWN mismatch - no 町'
            issues.append((lc, seq, name, jp, ward, issue))
    
    # Mon/gate should have 門
    if ('Mon' in name or 'mon' in name) and '門' not in jp:
        if name.endswith('Mon') or 'Mon (' in name or 'mon (' in name:
            issue = 'GATE mismatch - no 門'
            issues.append((lc, seq, name, jp, ward, issue))
    
    # 4. Check for direction mismatches
    if 'Higashi' in name or 'Higashi-' in name:
        if '東' not in jp:
            issue = 'HIGASHI but no 東'
            issues.append((lc, seq, name, jp, ward, issue))
    
    if 'Nishi' in name or 'Nishi-' in name:
        if '西' not in jp:
            issue = 'NISHI but no 西'
            issues.append((lc, seq, name, jp, ward, issue))
    
    if 'Minami' in name or 'Minami-' in name:
        if '南' not in jp:
            issue = 'MINAMI but no 南'
            issues.append((lc, seq, name, jp, ward, issue))
    
    if 'Kita' in name or 'Kita-' in name:
        if '北' not in jp:
            issue = 'KITA but no 北'
            issues.append((lc, seq, name, jp, ward, issue))
    
    # 5. Check for duplicate names on same line
    # (same English name, same line, different sequence = error)
    # This will be checked separately below

# Check for duplicate station names on same line
line_names = defaultdict(list)
for _, row in stations.iterrows():
    lc = str(row.get('line_code', '')).strip()
    name = str(row.get('name_en', '')).strip()
    seq = int(row.get('sequence', 0))
    jp = str(row.get('name_jp', '')).strip()
    line_names[(lc, name)].append((seq, jp))

print("\n=== DUPLICATE ENGLISH NAMES ON SAME LINE ===")
for (lc, name), entries in line_names.items():
    if len(entries) > 1:
        jps = [jp for _, jp in entries]
        if len(set(jps)) > 1:
            detail = ', '.join([f"s{seq}={jp}" for seq, jp in entries])
            issues.append((lc, 0, name, detail, '', 'DUPLICATE NAME, DIFFERENT KANJI'))
            print(f"  {lc} {name}: {detail}")
        else:
            detail = ', '.join([f"s{seq}" for seq, _ in entries])
            print(f"  {lc} {name}: SAME KANJI at seq {detail} (probably interchange)")

# Check for same kanji, different English names (cross-line)
kanji_names = defaultdict(list)
for _, row in stations.iterrows():
    lc = str(row.get('line_code', '')).strip()
    name = str(row.get('name_en', '')).strip()
    jp = str(row.get('name_jp', '')).strip()
    kanji_names[jp].append((lc, name))

print("\n=== SAME KANJI, DIFFERENT ENGLISH NAMES (CROSS-LINE) ===")
for jp, entries in kanji_names.items():
    if len(entries) > 1:
        base_names = [re.sub(r'\s*\([A-Z]\)\s*$', '', n).strip() for lc, n in entries]
        unique_bases = set(base_names)
        if len(unique_bases) > 1:
            detail = ', '.join([f"{lc} {name}" for lc, name in entries])
            issues.append(('', 0, detail, jp, '', 'CROSS-LINE KANJI MISMATCH'))
            print(f"  {jp:20s} -> {detail}")

# Print all issues
print(f"\n=== ALL ISSUES ({len(issues)}) ===\n")
for lc, seq, name, jp, ward, issue in issues:
    print(f"  {lc:2s} s{seq:02d}  {name:45s}  {jp:20s}  {ward:15s}  -> {issue}")

print(f"\nTotal stations: {len(stations)}")
print(f"Total issues: {len(issues)}")
