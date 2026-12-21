import requests, json, sys, re, time
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

API_URL = config['wiki']['url']
S = requests.Session()
S.headers.update({'User-Agent': 'Takeru-Sync/1.0 (Letta Code)'})

r = S.get(API_URL, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
login_token = r.json()['query']['tokens']['logintoken']
r = S.post(API_URL, data={'action': 'login', 'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'], 'lgtoken': login_token, 'format': 'json'})
print(f"Login: {r.json().get('login', {}).get('result')}")

r = S.get(API_URL, params={'action': 'query', 'meta': 'tokens', 'format': 'json'})
edit_token = r.json()['query']['tokens']['csrftoken']

def pull_article(title):
    r = S.get(API_URL, params={'action': 'parse', 'page': title, 'prop': 'wikitext', 'format': 'json'}, timeout=30)
    data = r.json()
    return data['parse']['wikitext']['*'] if 'parse' in data else None

def push_article(title, text, summary):
    r = S.post(API_URL, data={'action': 'edit', 'title': title, 'text': text,
        'token': edit_token, 'summary': summary, 'format': 'json', 'bot': '1'})
    result = r.json()
    if 'edit' in result and result['edit']['result'] == 'Success':
        print(f"  Pushed '{title}' — revid {result['edit'].get('newrevid', '?')}")
        return True
    else:
        print(f"  FAILED '{title}': {result}")
        return False

# Fix Tokuyama Line — replace Infobox Public transit with Infobox rail line
print("=== Fixing Tokuyama Line infobox ===")
content = pull_article('Tokuyama Line')
if content:
    # Print the full infobox to see what we're working with
    infobox_match = re.search(r'\{\{Infobox Public transit.*?\n\}\}', content, re.DOTALL)
    if infobox_match:
        old_infobox = infobox_match.group(0)
        print("  Old infobox:")
        print(old_infobox[:600])

        # Build new infobox matching the standard format
        new_infobox = """{{Infobox rail line
| logo = Okami Metro Tokuyama line symbol.svg
| logosize = 50px
| name = Tokuyama Line
| color = 910f91
| mapcolor = Purple ({{color box|#910f91|border=darkgray}})
| type = [[Rapid transit]]
| system = [[Okami Metro]]
| status = Operating
| locale = [[Okami]], [[Okaiken]]
| terminals = [[Tokai Station|Tokai]]<br>[[Hikari-cho]]
| stations = 21
| start = [[Tokai Station|Tokai]]
| end = [[Hikari-cho]]
| open = 1969
| owner = [[Okami Metro Co., Ltd.]]
| operator = [[Okami Metro Co., Ltd.]]
| stock = [[Okami Metro 5000 series|5000 series]]
| track gauge = {{RailGauge|sg|allk=on}}
| el = 1,500 V DC [[overhead catenary]]
| length = {{cvt|10.5|km|mi|abbr=on}}
| speed = {{cvt|80|km/h|abbr=on}}
}}"""

        content = content.replace(old_infobox, new_infobox)
        push_article('Tokuyama Line', content, 'Fix: Replace Infobox Public transit with Infobox rail line to match other Metro articles')
    else:
        print("  Could not find Infobox Public transit")
