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

# Check Template:Infobox rail line
r = session.get(api_url, params={
    'action': 'parse', 'page': 'Template:Infobox rail line', 'prop': 'wikitext', 'format': 'json'
})
data = r.json()
if 'parse' in data:
    template_text = data['parse']['wikitext']['*']
    print(f"Template length: {len(template_text)} chars")
    # Look for color-related parameters
    import re
    # Find parameter definitions
    params = re.findall(r'\|[\s]*([\w_]+)[\s]*=', template_text)
    color_params = [p for p in params if 'color' in p.lower() or 'colour' in p.lower()]
    print(f"Color-related params: {color_params}")
    # Also look for the header styling
    if 'color' in template_text.lower():
        # Find the context around 'color'
        idx = template_text.lower().find('color')
        while idx != -1:
            context = template_text[max(0,idx-50):idx+80]
            print(f"  ...{context}...")
            idx = template_text.lower().find('color', idx+1)
            if idx > 5000:
                break
else:
    print(f"Template not found: {data.get('error', {}).get('info', 'unknown')}")
    # Try to create it based on Wikipedia's version
    print("Template:Infobox rail line does not exist on this wiki!")
    print("Need to import it or create a compatible one.")
