import requests, json, os, time, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)

wiki_url = config['wiki']['url']
bot_user = config['wiki']['bot_username']
bot_pass = config['wiki']['bot_password']

session = requests.Session()
headers = {'User-Agent': 'Takeru-Sync/1.0'}

login_token_resp = session.get(wiki_url, params={'action':'query','meta':'tokens','type':'login','format':'json'}, headers=headers)
login_token = login_token_resp.json()['query']['tokens']['logintoken']
login_resp = session.post(wiki_url, data={'action':'login','lgname':bot_user,'lgpassword':bot_pass,'lgtoken':login_token,'format':'json'}, headers=headers)
print('Login:', login_resp.json()['login']['result'])

csrf_resp = session.get(wiki_url, params={'action':'query','meta':'tokens','format':'json'}, headers=headers)
csrf_token = csrf_resp.json()['query']['tokens']['csrftoken']

BASE = 'B:/02_GIT CONNECTED/wiki/articles'

def find_file(rel_path):
    """Try to find a file, checking multiple possible locations."""
    full = os.path.join(BASE, rel_path)
    if os.path.exists(full):
        return full
    # Try without Countries/Okaiken/ prefix in subdirs
    basename = os.path.basename(rel_path)
    parent = os.path.dirname(rel_path)
    
    # Search in subdirectories of the parent
    search_dir = os.path.join(BASE, parent)
    if os.path.isdir(search_dir):
        for root, dirs, files in os.walk(search_dir):
            if basename in files:
                return os.path.join(root, basename)
    
    # Global search as last resort (slow)
    for root, dirs, files in os.walk(BASE):
        if basename in files:
            return os.path.join(root, basename)
    
    return None

# (relative_path, wiki_title, summary_override)
push_list = [
    # Continents/Fosia (6)
    ("Continents/Fosia/An-Ming Understanding.mediawiki", "An-Ming Understanding", None),
    ("Continents/Fosia/Daras.mediawiki", "Daras", None),
    ("Continents/Fosia/Darasian Socialist Revolution.mediawiki", "Darasian Socialist Revolution", None),
    ("Continents/Fosia/Great Disappointment.mediawiki", "Great Disappointment", None),
    ("Continents/Fosia/Sea Wolves.mediawiki", "Sea Wolves", None),
    ("Continents/Fosia/Shansi.mediawiki", "Shansi", None),
    # Countries/Dagit (3)
    ("Countries/Dagit/Akyatan.mediawiki", "Akyatan", None),
    ("Countries/Dagit/Dagit.mediawiki", "Dagit", None),
    ("Countries/Dagit/Ernesto Lacunya.mediawiki", "Ernesto Lacunya", None),
    # Countries/Nakamizu (4)
    ("Countries/Nakamizu/Guided Capitalism.mediawiki", "Guided Capitalism", None),
    ("Countries/Nakamizu/Kawaei Clan.mediawiki", "Kawaei Clan", None),
    ("Countries/Nakamizu/Nakamizu.mediawiki", "Nakamizu", None),
    ("Countries/Nakamizu/Nanami (sekami).mediawiki", "Nanami (sekami)", None),
    # Countries/Okaiken (66)
    ("Countries/Okaiken/Anjo Motonobu.mediawiki", "Anjo Motonobu", None),
    ("Countries/Okaiken/Fumihiro Takanaka.mediawiki", "Fumihiro Takanaka", None),
    ("Countries/Okaiken/Fumio Goto.mediawiki", "Fumio Goto", None),
    ("Countries/Okaiken/Guided Capitalism (Okaiken).mediawiki", "Guided Capitalism (Okaiken)", None),
    ("Countries/Okaiken/Guided Capitalism.mediawiki", "Guided Capitalism", None),
    ("Countries/Okaiken/Harujima.mediawiki", "Harujima", None),
    ("Countries/Okaiken/Heitaro Seda.mediawiki", "Heitaro Seda", None),
    ("Countries/Okaiken/Hideaki Fujio.mediawiki", "Hideaki Fujio", None),
    ("Countries/Okaiken/Hinomae.mediawiki", "Hinomae", None),
    ("Countries/Okaiken/History of Okaiken.mediawiki", "History of Okaiken", None),
    ("Countries/Okaiken/History/History of Okaiken.mediawiki", "History of Okaiken", None),
    ("Countries/Okaiken/Schism of the Dual Suns.mediawiki", "Schism of the Dual Suns", None),
    ("Countries/Okaiken/History/Timeline of Okaiken history.mediawiki", "Timeline of Okaiken history", None),
    ("Countries/Okaiken/Ichiro Hatoyama.mediawiki", "Ichiro Hatoyama", None),
    ("Countries/Okaiken/Juichi Miyazaki.mediawiki", "Juichi Miyazaki", None),
    ("Countries/Okaiken/Junichiro Okazaki.mediawiki", "Junichiro Okazaki", None),
    ("Countries/Okaiken/Enoki Kanezane.mediawiki", "Kanezane Enoki", None),
    ("Countries/Okaiken/Katsuya Okada.mediawiki", "Katsuya Okada", None),
    ("Countries/Okaiken/Kenshin Hirota.mediawiki", "Kenshin Hirota", None),
    ("Countries/Okaiken/Kentaro Tokuyama.mediawiki", "Kentaro Tokuyama", None),
    ("Countries/Okaiken/Kenzan Mihashi.mediawiki", "Kenzan Mihashi", None),
    ("Countries/Okaiken/Kiichiro Hiranuma.mediawiki", "Kiichiro Hiranuma", None),
    ("Countries/Okaiken/Kinmochi Saionji.mediawiki", "Kinmochi Saionji", None),
    ("Countries/Okaiken/Koki Hirota.mediawiki", "Koki Hirota", None),
    ("Countries/Okaiken/List of Emperors of Okaiken.mediawiki", "List of Emperors of Okaiken", None),
    ("Countries/Okaiken/List of Prime Ministers of Okaiken.mediawiki", "List of Prime Ministers of Okaiken", None),
    ("Countries/Okaiken/Masaaki Fukuda.mediawiki", "Masaaki Fukuda", None),
    ("Countries/Okaiken/Masaharu Ashikaga.mediawiki", "Masaharu Ashikaga", None),
    ("Countries/Okaiken/Masahito.mediawiki", "Masahito", None),
    ("Countries/Okaiken/Masazumi Kato.mediawiki", "Masazumi Kato", None),
    ("Countries/Okaiken/Matsu Noba.mediawiki", "Matsu Noba", None),
    ("Countries/Okaiken/Michio Watanabe.mediawiki", "Michio Watanabe", None),
    ("Countries/Okaiken/Minatojima.mediawiki", "Minatojima", None),
    ("Countries/Okaiken/Mitsunari Taku.mediawiki", "Mitsunari Taku", None),
    ("Countries/Okaiken/Music of Okaiken.mediawiki", "Music of Okaiken", None),
    ("Countries/Okaiken/Naoto Emi.mediawiki", "Naoto Emi", None),
    ("Countries/Okaiken/Okaiken general election, 2016.mediawiki", "Okaiken general election, 2016", None),
    ("Countries/Okaiken/Events/Okaiken general election, 2016.mediawiki", "Okaiken general election, 2016", None),
    ("Countries/Okaiken/Okaiken Sanese.mediawiki", "Okaiken Sanese", None),
    ("Countries/Okaiken/Okaiken.mediawiki", "Okaiken", None),
    ("Countries/Okaiken/Okaiken-Shansi relations.mediawiki", "Okaiken-Shansi relations", "Fenia->Shansi rename via Takeru"),
    ("Countries/Okaiken/Okaiken-Nakamizu relations.mediawiki", "Okaiken-Nakamizu relations", None),
    ("Countries/Okaiken/Okaiken-Zong relations.mediawiki", "Okaiken-Zong relations", None),
    ("Countries/Okaiken/People/Reo Nakasone.mediawiki", "Reo Nakasone", None),
    ("Countries/Okaiken/People/Takeru Fujimoto.mediawiki", "Takeru Fujimoto", None),
    ("Countries/Okaiken/Reijiro Masuko.mediawiki", "Reijiro Masuko", None),
    ("Countries/Okaiken/Reijiro Wakatsuki.mediawiki", "Reijiro Wakatsuki", None),
    ("Countries/Okaiken/Revolution The Chosen One.mediawiki", "Revolution The Chosen One", None),
    ("Countries/Okaiken/Ryuichi Koyanagi.mediawiki", "Ryuichi Koyanagi", None),
    ("Countries/Okaiken/Sanese En.mediawiki", "Sanese En", None),
    ("Countries/Okaiken/Sanese language.mediawiki", "Sanese language", None),
    ("Countries/Okaiken/Sanese people.mediawiki", "Sanese people", None),
    ("Countries/Okaiken/Seinosuke Matsuoka.mediawiki", "Seinosuke Matsuoka", None),
    ("Countries/Okaiken/Shishido Hayashi.mediawiki", "Shishido Hayashi", None),
    ("Countries/Okaiken/Sho Konoe.mediawiki", "Sho Konoe", None),
    ("Countries/Okaiken/Tadahisa Johei.mediawiki", "Tadahisa Johei", None),
    ("Countries/Okaiken/Tago Shoka.mediawiki", "Tago Shoka", None),
    ("Countries/Okaiken/Takaaki Kato.mediawiki", "Takaaki Kato", None),
    ("Countries/Okaiken/Takanibu Kinoshita.mediawiki", "Takanibu Kinoshita", None),
    ("Countries/Okaiken/Fukuda Takeo.mediawiki", "Takeo Fukuda", None),
    ("Countries/Okaiken/Toki Hira.mediawiki", "Toki Hira", None),
    ("Countries/Okaiken/Tsutomu Hata.mediawiki", "Tsutomu Hata", None),
    ("Countries/Okaiken/Foreign policy of Okaiken.mediawiki", "Foreign policy of Okaiken", None),
    ("Countries/Okaiken/Foreign/Foreign policy of Okaiken.mediawiki", "Foreign policy of Okaiken", None),
    ("Countries/Okaiken/Military/Sanese Air Force.mediawiki", "Sanese Air Force", None),
    ("Countries/Okaiken/Military/Sanese Imperial Army.mediawiki", "Sanese Imperial Army", None),
    ("Countries/Okaiken/Military/Sanese Imperial Navy.mediawiki", "Sanese Imperial Navy", None),
    ("Countries/Okaiken/Sports/Okaiken national football team.mediawiki", "Okaiken national football team", None),
    # Other
    ("Other/1986 AFA World Cup.mediawiki", "1986 AFA World Cup", None),
    ("Other/AFA World Cup.mediawiki", "AFA World Cup", None),
    ("Other/Demographics of Burawa.mediawiki", "Demographics of Burawa", None),
    ("Other/Emerging power.mediawiki", "Emerging power", None),
    ("Other/Golden Age of Zong.mediawiki", "Golden Age of Zong", None),
    # Regions (2)
    ("Regions/Dagit.mediawiki", "Dagit", None),
    ("Regions/Zong.mediawiki", "Zong", None),
    # Templates (5)
    ("Templates/Template_Country data Shansi.mediawiki", "Template:Country data Shansi", None),
    ("Templates/Template_Foreign relations of Okaiken.mediawiki", "Template:Foreign relations of Okaiken", None),
    ("Templates/Template_Infobox former country autocat.mediawiki", "Template:Infobox former country autocat", None),
    ("Templates/Template_Professional wrestling sidebar.mediawiki", "Template:Professional wrestling sidebar", None),
    # unorganized (1)
    ("unorganized/Cinc Parets.mediawiki", "Cinc Parets", None),
]

# Deduplicate by wiki title
seen_titles = set()
deduped = []
for rel_path, title, summary in push_list:
    if title not in seen_titles:
        seen_titles.add(title)
        deduped.append((rel_path, title, summary))
push_list = deduped

success = 0
fail = 0
skipped = 0

for i, (rel_path, title, summary_override) in enumerate(push_list):
    full_path = find_file(rel_path)
    if not full_path:
        print(f"[{i+1}/{len(push_list)}] SKIP: {title} - not found")
        skipped += 1
        continue

    try:
        with open(full_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"[{i+1}/{len(push_list)}] SKIP: {title} - read error: {e}")
        skipped += 1
        continue

    summary = summary_override or f'Fenia to Shansi rename + content updates via Takeru (Letta Code auto-sync)'

    try:
        edit_resp = session.post(wiki_url, data={
            'action':'edit',
            'title':title,
            'text':content,
            'summary':summary,
            'bot':True,
            'token':csrf_token,
            'format':'json'
        }, headers=headers, timeout=120)
        result = edit_resp.json()
        if 'edit' in result:
            revid = result['edit'].get('newrevid', result['edit'].get('result', 'nochange'))
            print(f"[{i+1}/{len(push_list)}] OK: {title} - revid {revid} ({len(content)} chars)")
            success += 1
        else:
            err = result.get('error', result)
            print(f"[{i+1}/{len(push_list)}] FAIL: {title} - {err}")
            fail += 1
    except Exception as e:
        print(f"[{i+1}/{len(push_list)}] ERROR: {title} - {e}")
        fail += 1

    if (i+1) % 10 == 0:
        time.sleep(1)

print(f"\n=== DONE ===")
print(f"Success: {success}")
print(f"Failed: {fail}")
print(f"Skipped: {skipped}")
print(f"Total: {len(push_list)}")
