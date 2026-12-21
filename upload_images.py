import requests, os, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
requests.packages.urllib3.disable_warnings()

API = 'https://talod.miraheze.org/w/api.php'
USERNAME = os.environ['TALOD_BOT_USERNAME']
PASSWORD = os.environ['TALOD_BOT_PASSWORD']
TIMEOUT = 60

src = r'C:\Users\Carl\OneDrive\Pictures\02_CITY JOURNAL ARCHIVES\00_OKAIKEN MAIN ARCHIVES\07_MAIN WIKI\02_PARLIAMENT\I02_Ikazaki Era\Ikazaki Dailies'
uploads = [
    ('Firefly_gpt-image_Editorial political photography, photorealistic. A stern Japanese diet session.png', 'Kousuke Ikazaki Diet Testimony.png'),
    ('Firefly_gpt-image_Editorial political photography, photorealistic. A stern Japanese man in his mid-fort 308236.png', 'Kousuke Ikazaki Cabinet Formation.png'),
    ('Firefly_gpt-image_Editorial political photography, photorealistic. A stern Japaneseman in his mid-.png', 'Kousuke Ikazaki Kizan Strategy Review.png'),
]

s = requests.Session()
s.headers.update({'User-Agent': 'TALOD-Bot/1.0 (https://talod.miraheze.org; contact: carl.sotomil42@gmail.com)'})

print('Logging in...', flush=True)
r = s.post(API, data={'action': 'query', 'meta': 'tokens', 'type': 'login', 'format': 'json'}, verify=False, timeout=TIMEOUT)
token = r.json()['query']['tokens']['logintoken']
r = s.post(API, data={'action': 'login', 'lgname': USERNAME, 'lgpassword': PASSWORD, 'lgtoken': token, 'format': 'json'}, verify=False, timeout=TIMEOUT)
result = r.json()['login']['result']
print('Login:', result, flush=True)
assert result == 'Success', r.json()

for local_name, wiki_name in uploads:
    path = os.path.join(src, local_name)
    print(f'Uploading {wiki_name} ({os.path.getsize(path)//1024} KB)...', flush=True)
    r = s.post(API, data={'action': 'query', 'meta': 'tokens', 'type': 'csrf', 'format': 'json'}, verify=False, timeout=TIMEOUT)
    csrf = r.json()['query']['tokens']['csrftoken']
    with open(path, 'rb') as fh:
        r = s.post(API, data={
            'action': 'upload', 'filename': wiki_name,
            'comment': 'Image for [[Kousuke Ikazaki]] article',
            'ignorewarnings': '1', 'token': csrf, 'format': 'json',
        }, files={'file': (wiki_name, fh, 'image/png')}, verify=False, timeout=180)
    j = r.json()
    if j.get('upload', {}).get('result') == 'Success':
        print(f'OK: {wiki_name} uploaded', flush=True)
    else:
        print(f'FAIL: {wiki_name}: {j}', flush=True)
print('Done.', flush=True)
