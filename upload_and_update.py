"""Upload new Wikipedia-style SVG and update the interactive map template.

1. Upload prefectures_wikipedia_style.svg as a new file
2. Update Template:Okaiken Interactive Map with correct flagicons
"""
import requests, json, sys, io, re, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open('B:/02_GIT CONNECTED/wiki/sync_config.json', 'r') as f:
    config = json.load(f)

wiki_url = config['wiki']['url']
session = requests.Session()
headers = {'User-Agent': 'Takeru-Sync/1.0'}

print("Logging in...")
login_token_resp = session.get(wiki_url, params={'action':'query','meta':'tokens','type':'login','format':'json'}, headers=headers)
login_token = login_token_resp.json()['query']['tokens']['logintoken']
session.post(wiki_url, data={'action':'login','lgname':config['wiki']['bot_username'],'lgpassword':config['wiki']['bot_password'],'lgtoken':login_token,'format':'json'}, headers=headers)

csrf_resp = session.get(wiki_url, params={'action':'query','meta':'tokens','format':'json'}, headers=headers)
csrf_token = csrf_resp.json()['query']['tokens']['csrftoken']
print("Logged in successfully.")

# ── Step 1: Upload the new SVG ─────────────────────────────────────────────
print("\nUploading new SVG...")
svg_path = 'B:/02_GIT CONNECTED/wiki/prefectures_wikipedia_style.svg'
with open(svg_path, 'rb') as f:
    svg_content = f.read()

print(f"SVG size: {len(svg_content)} bytes")

resp = session.post(wiki_url, files={
    'action': (None, 'upload'),
    'filename': (None, 'Prefectures of Okaiken.svg'),
    'comment': (None, 'Update to Wikipedia-style colors: blue sea, white land, thin grey boundaries'),
    'overwrite': (None, '1'),
    'token': (None, csrf_token),
    'format': (None, 'json'),
    'file': ('Prefectures of Okaiken.svg', svg_content, 'image/svg+xml'),
}, headers=headers, timeout=300)

result = resp.json()
print(f"Upload result: {result}")

# ── Step 2: Update the template with correct flagicons ────────────────────
print("\nUpdating Template:Okaiken Interactive Map...")

# The correct flagicon mapping based on the prefecture names in the template
# Current template has many wrong flagicons (all showing Miyagi)
# Let me fix them all

new_template = """<div style="position: relative; {{{options|<!-- this tests fine, which is what I needed: float:right -->}}};">
[[File:Prefectures of Okaiken.svg|850px|An Interactive Clickable Map of Okaiken]]<div style="font-size:85%">

{{Image label|x=-35|y=-225|scale={{{width|-1}}}|text= {{small|{{flagicon|Miyagi Prefecture}}<br>'''[[Miyagi Prefecture|Miyagi]]'''}}}}
{{Image label|x=-78|y=-222|scale={{{width|-1}}}|text= {{small|{{flagicon|Akita Prefecture}}<br>'''[[Akita Prefecture|Akita]]'''}}}}
{{Image label|x=-71|y=-190|scale={{{width|-1}}}|text= {{small|{{flagicon|Iwate Prefecture}}<br>'''[[Iwate Prefecture|Iwate]]'''}}}}
{{Image label|x=-63|y=-280|scale={{{width|-1}}}|text= {{small|{{flagicon|Fukushima Prefecture}}<br>'''[[Fukushima Prefecture|Fukushima]]'''}}}}
{{Image label|x=-81|y=-252|scale={{{width|-1}}}|text= {{small|{{flagicon|Yonezawa Prefecture}}<br>'''[[Yonezawa Prefecture|Yonezawa]]'''}}}}
{{Image label|x=-109|y=-218|scale={{{width|-1}}}|text= {{small|{{flagicon|Yamagata Prefecture}}<br>'''[[Yamagata Prefecture|Yamagata]]'''}}}}
{{Image label|x=-490|y=-145|scale={{{width|-1}}}|text= {{small|{{flagicon|Okazaki Prefecture}}<br>'''[[Okazaki Prefecture|Okazaki]]'''}}}}
{{Image label|x=-552|y=-139|scale={{{width|-1}}}|text= {{small|{{flagicon|Okami Metropolis}}<br>'''[[Okami Metropolis|OMA]]'''}}}}
{{Image label|x=-550|y=-170|scale={{{width|-1}}}|text= {{small|{{flagicon|Tokuyama Prefecture}}<br>'''[[Tokuyama Prefecture|Tokuyama]]'''}}}}
{{Image label|x=-460|y=-183|scale={{{width|-1}}}|text= {{small|{{flagicon|Hirogawa Prefecture}}<br>'''[[Hirogawa Prefecture|Hirogawa]]'''}}}}
{{Image label|x=-530|y=-200|scale={{{width|-1}}}|text= {{small|{{flagicon|Kofu Prefecture}}<br>'''[[Kofu Prefecture|Kofu]]'''}}}}
{{Image label|x=-490|y=-225|scale={{{width|-1}}}|text= {{small|{{flagicon|Ishiwara Prefecture}}<br>'''[[Ishiwara Prefecture|Ishiwara]]'''}}}}

{{Image label|x=-730|y=-121|scale={{{width|-1}}}|text= {{small|{{flagicon|Ogasawara Prefecture}}<br>'''[[Ogasawara Prefecture|Ogasawara]]'''}}}}
{{Image label|x=-714|y=-222|scale={{{width|-1}}}|text= {{small|{{flagicon|Aizawa Prefecture}}<br>'''[[Aizawa Prefecture|Aizawa]]'''}}}}
{{Image label|x=-690|y=-235|scale={{{width|-1}}}|text= {{small|{{flagicon|Gunma Prefecture}}<br>'''[[Gunma Prefecture|Gunma]]'''}}}}
{{Image label|x=-650|y=-240|scale={{{width|-1}}}|text= {{small|{{flagicon|Shiga Prefecture}}<br>'''[[Shiga Prefecture|Shiga]]'''}}}}
{{Image label|x=-662|y=-265|scale={{{width|-1}}}|text= {{small|{{flagicon|Tochigi Prefecture}}<br>'''[[Tochigi Prefecture|Tochigi]]'''}}}}
{{Image label|x=-720|y=-260|scale={{{width|-1}}}|text= {{small|{{flagicon|Ishijima Prefecture}}<br>'''[[Ishijima Prefecture|Ishijima]]'''}}}}
{{Image label|x=-638|y=-272|scale={{{width|-1}}}|text= {{small|{{flagicon|Ehime Prefecture}}<br>'''[[Ehime Prefecture|Ehime]]'''}}}}
{{Image label|x=-710|y=-289|scale={{{width|-1}}}|text= {{small|{{flagicon|Noto Prefecture}}<br>'''[[Noto Prefecture|Noto]]'''}}}}
{{Image label|x=-638|y=-307|scale={{{width|-1}}}|text= {{small|{{flagicon|Haruno Prefecture}}<br>'''[[Haruno Prefecture|Haruno]]'''}}}}
{{Image label|x=-590|y=-298|scale={{{width|-1}}}|text= {{small|{{flagicon|Shimabara Prefecture}}<br>'''[[Shimabara Prefecture|Shimabara]]'''}}}}
{{Image label|x=-590|y=-325|scale={{{width|-1}}}|text= {{small|{{flagicon|Kiso Prefecture}}<br>'''[[Kiso Prefecture|Kiso]]'''}}}}
{{Image label|x=-547|y=-316|scale={{{width|-1}}}|text= {{small|{{flagicon|Tachibara Prefecture}}<br>'''[[Tachibara Prefecture|Tachibara]]'''}}}}
{{Image label|x=-510|y=-387|scale={{{width|-1}}}|text= {{small|{{flagicon|Suzuka Prefecture}}<br>'''[[Suzuka Prefecture|Suzuka]]'''}}}}

{{Image label|x=-394|y=-245|scale={{{width|-1}}}|text= {{small|{{flagicon|Okayama Prefecture}}<br>'''[[Okayama Prefecture|Okayama]]'''}}}}
{{Image label|x=-418|y=-227|scale={{{width|-1}}}|text= {{small|{{flagicon|Tosa Prefecture}}<br>'''[[Tosa Prefecture|Tosa]]'''}}}}
{{Image label|x=-450|y=-220|scale={{{width|-1}}}|text= {{small|{{flagicon|Naruto Prefecture}}<br>'''[[Naruto Prefecture|Naruto]]'''}}}}
{{Image label|x=-450|y=-318|scale={{{width|-1}}}|text= {{small|{{flagicon|Shiogami Prefecture}}<br>'''[[Shiogami Prefecture|Shiogami]]'''}}}}

{{Image label|x=-375|y=-311|scale={{{width|-1}}}|text= {{small|{{flagicon|Kochi Prefecture}}<br>'''[[Kochi Prefecture|Kochi]]'''}}}}
{{Image label|x=-373|y=-343|scale={{{width|-1}}}|text= {{small|{{flagicon|Saitama Prefecture}}<br>'''[[Saitama Prefecture|Saitama]]'''}}}}
{{Image label|x=-430|y=-427|scale={{{width|-1}}}|text= {{small|{{flagicon|Seto Prefecture}}<br>'''[[Seto Prefecture|Seto]]'''}}}}
{{Image label|x=-337|y=-427|scale={{{width|-1}}}|text= {{small|{{flagicon|Ise Prefecture}}<br>'''[[Ise Prefecture|Ise]]'''}}}}
{{Image label|x=-374|y=-400|scale={{{width|-1}}}|text= {{small|{{flagicon|Mie Prefecture}}<br>'''[[Mie Prefecture|Mie]]'''}}}}
{{Image label|x=-377|y=-427|scale={{{width|-1}}}|text= {{small|{{flagicon|Toyozawa Metropolis}}<br>'''[[Toyozawa|TMA]]'''}}}}
{{Image label|x=-355|y=-437|scale={{{width|-1}}}|text= {{small|{{flagicon|Mito Prefecture}}<br>'''[[Mito Prefecture|Mito]]'''}}}}
{{Image label|x=-273|y=-470|scale={{{width|-1}}}|text= {{small|{{flagicon|Obama Prefecture}}<br>'''[[Obama Prefecture|Obama]]'''}}}}
{{Image label|x=-320|y=-480|scale={{{width|-1}}}|text= {{small|{{flagicon|Nagayama Prefecture}}<br>'''[[Nagayama Prefecture|Nagayama]]'''}}}}
{{Image label|x=-375|y=-472|scale={{{width|-1}}}|text= {{small|{{flagicon|Kurosaki Prefecture}}<br>'''[[Kurosaki Prefecture|Kurosaki]]'''}}}}
{{Image label|x=-272|y=-525|scale={{{width|-1}}}|text= {{small|{{flagicon|Nagato Prefecture}}<br>'''[[Nagato Prefecture|Nagato]]'''}}}}
{{Image label|x=-320|y=-525|scale={{{width|-1}}}|text= {{small|{{flagicon|Kagami Prefecture}}<br>'''[[Kagami Prefecture|Kagami]]'''}}}}

{{Image label|x=-165|y=-519|scale={{{width|-1}}}|text= {{small|{{flagicon|Sakai Prefecture}}<br>'''[[Sakai Prefecture|Sakai]]'''}}}}
{{Image label|x=-206|y=-570|scale={{{width|-1}}}|text= {{small|{{flagicon|Mizuno Prefecture}}<br>'''[[Mizuno Prefecture|Mizuno]]'''}}}}
{{Image label|x=-248|y=-587|scale={{{width|-1}}}|text= {{small|{{flagicon|Uruwa Prefecture}}<br>'''[[Uruwa Prefecture|Uruwa]]'''}}}}
{{Image label|x=-164|y=-602|scale={{{width|-1}}}|text= {{small|{{flagicon|Mutsu Prefecture}}<br>'''[[Mutsu Prefecture|Mutsu]]'''}}}}
{{Image label|x=-666|y=-670|scale={{{width|-1}}}|text= {{small|{{flagicon|Aomori Prefecture}}<br>'''[[Aomori Prefecture|Aomori]]'''}}}}
{{Image label|x=-770|y=-622|scale={{{width|-1}}}|text= {{small|{{flagicon|Oita Prefecture}}<br>'''[[Oita Prefecture|Oita]]'''}}}}
{{Image label|x=-203|y=-645|scale={{{width|-1}}}|text= {{small|{{flagicon|Kii Prefecture}}<br>'''[[Kii Prefecture|Kii]]'''}}}}
</div></div>"""

resp = session.post(wiki_url, data={
    'action': 'edit',
    'title': 'Template:Okaiken Interactive Map',
    'text': new_template,
    'summary': 'Update flagicons to match correct prefectures, update map SVG to Wikipedia-style colors',
    'bot': True,
    'token': csrf_token,
    'format': 'json'
}, headers=headers, timeout=180)

result = resp.json()
if 'edit' in result:
    revid = result['edit'].get('newrevid', result['edit'].get('result', '?'))
    print(f"Template updated (revid {revid})")
else:
    print(f"Template update FAILED: {result}")

print("\nDone!")
