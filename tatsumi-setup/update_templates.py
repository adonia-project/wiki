import requests, json, sys
sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r'B:\02_GIT CONNECTED\wiki\sync_config.json'
with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    config = json.load(f)

api_url = config['wiki']['url']
session = requests.Session()
session.headers.update({'User-Agent': 'Takeru-Sync/2.0 (Letta Code)'})

# Login
r = session.get(api_url, params={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'})
token = r.json()['query']['tokens']['logintoken']
r = session.post(api_url, data={
    'action': 'login', 'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'], 'lgtoken': token, 'format': 'json'
})
print(f"Logged in: {r.json()['login']['result']}")

# Get CSRF token
r = session.get(api_url, params={'action': 'query', 'meta': 'tokens', 'format': 'json'})
csrf = r.json()['query']['tokens']['csrftoken']

# 1. Update Template:Okami Metro color
# Current: M=9370DB, B=4169E1, T=663300, H=DC143C, Z=F4A460, A=32CD32, C=009E60, I=D46F09, S=FFD700, G=008080, K=910F91, N=FF0099, P=71A7D8
# New (GIS authoritative): M=9370DB, T=F4A460, A=32CD32, C=009E60, B=4169E1, K=910F91, N=FF0099, I=D46F09, S=FFD700, D=663300, H=DC143C, G=008080, P=71A7D8
# Changes: T 663300->F4A460, remove Z, add D=663300

new_color_template = """<includeonly>{{#switch: {{uc:{{{1|}}}}}
  | M = 9370DB | T = F4A460 | A = 32CD32 | C = 009E60 | B = 4169E1 | K = 910F91 | N = FF0099 | I = D46F09 | S = FFD700 | D = 663300 | H = DC143C | G = 008080 | P = 71A7D8 | #default = A9A9A9
}}</includeonly><noinclude>
{{Documentation}}
</noinclude>"""

r = session.post(api_url, data={
    'action': 'edit', 'title': 'Template:Okami Metro color',
    'text': new_color_template, 'summary': 'Updated line colors to match GIS authority (T=Orange, D=Dark Brown, removed Z)',
    'token': csrf, 'format': 'json', 'bot': 'true'
})
result = r.json()
if 'error' in result:
    print(f"ERROR: {result['error']}")
else:
    print(f"Updated Template:Okami Metro color (rev {result['edit'].get('newrevid', '?')})")

# 2. Check Template:Okami Metro Station Numbering
r = session.get(api_url, params={
    'action': 'parse', 'page': 'Template:Okami Metro Station Numbering', 'prop': 'wikitext', 'format': 'json'
})
data = r.json()
if 'parse' in data:
    omsn_text = data['parse']['wikitext']['*']
    print(f"\n=== Template:Okami Metro Station Numbering ===")
    print(omsn_text[:2000])
    
    # Check if it needs updating (Z -> T, T -> D)
    if 'Z' in omsn_text and 'Z' in omsn_text:
        print("\n  -> Contains Z reference, may need updating")
else:
    print(f"\nTemplate:Okami Metro Station Numbering: {data.get('error', {}).get('info', 'unknown')}")
