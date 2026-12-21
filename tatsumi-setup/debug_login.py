import requests
import json
import sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'B:\02_GIT CONNECTED\wiki\sync_config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

wiki_url = config['wiki']['url']
print(f"Wiki URL: {wiki_url}")

session = requests.Session()

# Try to get a login token
params = {
    'action': 'query',
    'meta': 'tokens',
    'type': 'login',
    'format': 'json'
}
print(f"Requesting: {wiki_url} with params: {params}")
resp = session.get(wiki_url, params=params)
print(f"Status code: {resp.status_code}")
print(f"Response headers: {dict(resp.headers)}")
print(f"Response text (first 500 chars): {resp.text[:500]}")
print(f"Response URL: {resp.url}")
