import os, sys
sys.stdout.reconfigure(encoding='utf-8')

BASE = r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken'

def fix_file(path, replacements):
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    original = content
    for old, new in replacements:
        content = content.replace(old, new)
    if content != original:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    return False

# === Marcus Vance — remove ALL nihongo (he's Mercian) ===
mv = os.path.join(BASE, 'People', 'Marcus Vance.mediawiki')
mv_reps = [
    ('{{nihongo|"The Drill"|ザ・ドリル|Za Doriru}}', '"The Drill"'),
    ('{{nihongo|"44 Calibre"|44カリバル|Yonjūyon Karibaru}}', '"44 Calibre"'),
    ('{{nihongo|Derek Vance|デレク・ヴァンス}}', 'Derek Vance'),
    ('{{nihongo|Sarah Vance|サラ・ヴァンス}}', 'Sarah Vance'),
    ('{{nihongo|Daniel Vance|ダニエル・ヴァンス}}', 'Daniel Vance'),
    ('{{nihongo|Danny Viggo|ダニー・ヴィゴ}}', 'Danny Viggo'),
    ('{{nihongo|James "The Anvil" Carter|ジェームズ・カーター}}', 'James "The Anvil" Carter'),
    (' ({{nihongo|ザ・ドリル|Za Doriru}})', ''),
    (' ({{nihongo|44カリバル|Yonjūyon Karibaru}})', ''),
    (' ({{nihongo|マーシアン・マシン|Māshian Mashin}})', ''),
]

# === NOPW — remove non-Sanese names ===
nopw = os.path.join(BASE, 'NOPW.mediawiki')
nopw_reps = [
    ('{{nihongo|Marcus "The Drill" Vance|マーカス・ヴァンス}}', 'Marcus "The Drill" Vance'),
    ('{{nihongo|Mamadou Diallo|ママドゥ・ジャロ}}', 'Mamadou Diallo'),
    ('{{nihongo|Diego "The Cobra" Reyes|ディエゴ・レイエス}}', 'Diego "The Cobra" Reyes'),
    ('{{nihongo|Masua Leoni|マスア・レオニ}}', 'Masua Leoni'),
    ("{{nihongo|''Made in Nakamizu''|ミード・イン・ナカミズ}}", "''Made in Nakamizu''"),
]

# === Leoni Masua — remove Vaiahi names, cultural terms, English move names ===
# Keep: Sanese terms (Kuroshio/黒潮, Tribal Chief/部族の長, Head of Table/テーブルの頭, Made in Nakamizu)
lm = os.path.join(BASE, 'Leoni Masua.mediawiki')
lm_reps = [
    # Vaiahi personal names
    ('{{nihongo|Masua Leoni|マスア・レオニ}}', 'Masua Leoni'),
    ('{{nihongo|マスア・レオニ|Masua Reoni}}', 'Masua Reoni'),
    ('{{nihongo|Sika Masua|シカ・マスア}}', 'Sika Masua'),
    ('{{nihongo|Tala Masua|タラ・マスア}}', 'Tala Masua'),
    ('{{nihongo|Lina Masua|リナ・マスア}}', 'Lina Masua'),
    ('{{nihongo|Pesio Masua|ペシオ・マスア}}', 'Pesio Masua'),
    # Vaiahi cultural terms
    ("{{nihongo|''namo''|ナモ}}", "''namo''"),
    ("{{nihongo|''fa'asāmoa''|ファアサモア|\"the Samoan way\"}}", "''fa'asāmoa''"),
    ("{{nihongo|''taua''|タウア}}", "''taua''"),
    ("{{nihongo|''fa'alavelave''|ファアラヴェラヴェ}}", "''fa'alavelave''"),
    ("{{nihongo|''taualuga''|タウアルガ}}", "''taualuga''"),
    ("{{nihongo|''kāinga whetū''|カインガ・フェトゥ}}", "''kāinga whetū''"),
    # Vaiahi title (katakana, not meaningful kanji)
    ('{{nihongo|"The Rock of Fangatapu"|ファンガタプの岩|Fangatapu no Iwa}}', '"The Rock of Fangatapu"'),
    # English move names (katakana phonetic)
    ('{{nihongo|Twin Star Press|ツイン・スター・プレス}}', 'Twin Star Press'),
    ("{{nihongo|''Namo Strike''|ナモ・ストライク}}", "''Namo Strike''"),
    # Vaiahi title in nicknames
    (' ({{nihongo|ツイ・タウア|Tui Taua}})', ''),
    # Vaiahi title in body text
    ("{{nihongo|''Tui Taua''|ツイ・タウア|\"Warrior King\"}}", "''Tui Taua''"),
]

# === Professional Wrestling in Okaiken — remove non-Sanese names ===
pw = os.path.join(BASE, 'Professional Wrestling in Okaiken.mediawiki')
pw_reps = [
    ('{{nihongo|Malo Vaiahi|マロ・ヴァイアヒ}}', 'Malo Vaiahi'),
    ('{{nihongo|Taumafa Vaiahi|タウマファ・ヴァイアヒ}}', 'Taumafa Vaiahi'),
    ('{{nihongo|Masua Leoni|マスア・レオニ}}', 'Masua Leoni'),
    ('{{nihongo|Fangatapu|ファンガタプ}}', 'Fangatapu'),
    ('{{nihongo|Sika Masua|シカ・マスア}}', 'Sika Masua'),
    ('{{nihongo|Tama Uso|タマ・ウソ}}', 'Tama Uso'),
    ('{{nihongo|Riku Uso|リク・ウソ}}', 'Riku Uso'),
    ('{{nihongo|Island Uppercut|アイランド・アッパーカット}}', 'Island Uppercut'),
    ('{{nihongo|Double Splash|ダブル・スプラッシュ}}', 'Double Splash'),
    ('{{nihongo|Made in Nakamizu}}', 'Made in Nakamizu'),
]

# === Ryohei Maeda — remove "Speed Star" katakana phonetic ===
rm = os.path.join(BASE, 'People', 'Ryohei Maeda.mediawiki')
rm_reps = [
    ('{{nihongo|"Speed Star"|スピード・スター|Supīdo Sutā}}', '"Speed Star"'),
    (' ({{nihongo|スピード・スター|Supīdo Sutā}})', ''),
]

files = [
    (mv, mv_reps, 'Marcus Vance'),
    (nopw, nopw_reps, 'NOPW'),
    (lm, lm_reps, 'Leoni Masua'),
    (pw, pw_reps, 'Professional Wrestling in Okaiken'),
    (rm, rm_reps, 'Ryohei Maeda'),
]

for path, reps, name in files:
    changed = fix_file(path, reps)
    print(f"{'Fixed' if changed else 'No change'}: {name}")
