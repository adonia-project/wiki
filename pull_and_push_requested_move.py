import requests
import json
import os
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')

wp_api = 'https://en.wikipedia.org/w/api.php'
ta_api = 'https://talod.miraheze.org/w/api.php'

config_path = r'B:\02_GIT CONNECTED\wiki\sync_config.json'
with open(config_path, 'r', encoding='utf-8') as f:
    config = json.load(f)

templates_dir = r'B:\02_GIT CONNECTED\wiki\templates'
os.makedirs(templates_dir, exist_ok=True)

targets = [
    # Subpages & Children of Template:Requested move
    ("Template:Requested move/doc", "Requested_move_doc.mediawiki"),
    ("Template:Requested move/dated", "Requested_move_dated.mediawiki"),
    ("Template:Requested move/dated/doc", "Requested_move_dated_doc.mediawiki"),
    ("Template:Requested move/dated/mirror", "Requested_move_dated_mirror.mediawiki"),
    ("Template:Requested move/dated/mirror/doc", "Requested_move_dated_mirror_doc.mediawiki"),
    ("Template:Requested move/end", "Requested_move_end.mediawiki"),
    ("Template:Requested move/end/doc", "Requested_move_end_doc.mediawiki"),
    ("Template:Requested move/talk", "Requested_move_talk.mediawiki"),
    ("Template:Requested move/talk/mirror", "Requested_move_talk_mirror.mediawiki"),
    ("Template:Requested move/extended blank", "Requested_move_extended_blank.mediawiki"),
    ("Template:Requested move/date", "Requested_move_date.mediawiki"),
    ("Template:Requested move/old", "Requested_move_old.mediawiki"),
    ("Template:Requested move/old/doc", "Requested_move_old_doc.mediawiki"),
    ("Template:Requested move old", "Requested_move_old_redirect.mediawiki"),
    ("Template:Requested move old/doc", "Requested_move_old_doc_redirect.mediawiki"),
    ("Template:Requested moves", "Requested_moves.mediawiki"),
    ("Template:Requested move notice", "Requested_move_notice.mediawiki"),
    ("Template:Requested move notice/doc", "Requested_move_notice_doc.mediawiki"),

    # Module subpage
    ("Module:Requested move/doc", "Module_Requested_move_doc.mediawiki"),

    # Common shortcuts / aliases
    ("Template:Rm", "Rm.mediawiki"),
    ("Template:RM", "RM.mediawiki"),
    ("Template:Move-multi", "Move-multi.mediawiki"),
    ("Template:Move multi", "Move_multi.mediawiki"),
    ("Template:Movereq", "Movereq.mediawiki"),
    ("Template:RM notice", "RM_notice.mediawiki"),
    ("Template:Move notice", "Move_notice.mediawiki"),

    # Required Dependencies and Components
    ("Template:Check talk", "Check_talk.mediawiki"),
    ("Template:Check talk/doc", "Check_talk_doc.mediawiki"),
    ("Template:Check talk wp", "Check_talk_wp.mediawiki"),
    ("Template:Check talk wp/doc", "Check_talk_wp_doc.mediawiki"),
    ("Template:Issubst", "Issubst.mediawiki"),
    ("Template:Issubst/doc", "Issubst_doc.mediawiki"),
    ("Template:No ping", "No_ping.mediawiki"),
    ("Template:No ping/doc", "No_ping_doc.mediawiki"),
    ("Module:No ping", "Module_No_ping.lua"),
    ("Module:No ping/doc", "Module_No_ping_doc.mediawiki"),
    ("Template:Smallcaps", "Smallcaps.mediawiki"),
    ("Template:Smallcaps/styles.css", "Smallcaps_styles.css"),
    ("Template:Smallcaps/doc", "Smallcaps_doc.mediawiki"),
    ("Template:Pre", "Pre.mediawiki"),
    ("Template:Pre/styles.css", "Pre_styles.css"),
    ("Template:Pre/doc", "Pre_doc.mediawiki"),
    ("Template:Template link with subst", "Template_link_with_subst.mediawiki"),
    ("Template:Tls", "Tls.mediawiki"),
    ("Template:Template link expanded with subst", "Template_link_expanded_with_subst.mediawiki"),
    ("Template:Tlxs", "Tlxs.mediawiki"),
    ("Template:Tlsx", "Tlsx.mediawiki"),
    ("Template:RM top", "RM_top.mediawiki"),
    ("Template:RM top/doc", "RM_top_doc.mediawiki"),
    ("Template:Archive bottom", "Archive_bottom.mediawiki"),
    ("Template:Archive bottom/doc", "Archive_bottom_doc.mediawiki"),
    ("Template:RM bottom", "RM_bottom.mediawiki"),
    ("Template:Archive top", "Archive_top.mediawiki"),
    ("Template:Archive top/styles.css", "Archive_top_styles.css"),
    ("Template:Archive top/doc", "Archive_top_doc.mediawiki"),
    ("Template:RM templates", "RM_templates.mediawiki"),
    ("Template:Strong bad", "Strong_bad.mediawiki"),
    ("Template:Strongbad", "Strongbad.mediawiki"),
    ("Template:Rcat shell", "Rcat_shell.mediawiki"),
    ("Template:Subst only", "Subst_only.mediawiki"),
    ("Template:Never substitute", "Never_substitute.mediawiki"),
    ("Template:Nosubst", "Nosubst.mediawiki"),
    ("Template:Non-admin closure (requested moves)", "Non-admin_closure_requested_moves.mediawiki"),
    ("Template:RMnac", "RMnac.mediawiki"),
    ("Template:Non-admin page mover closure (requested moves)", "Non-admin_page_mover_closure_requested_moves.mediawiki"),
    ("Template:RMpmc", "RMpmc.mediawiki"),
]

wp_session = requests.Session()
wp_session.headers.update({'User-Agent': 'Takeru-Template-Sync/1.0 (https://talod.miraheze.org; bot)'})

ta_session = requests.Session()
ta_session.headers.update({'User-Agent': 'Takeru-Sync/1.0'})

# 1. Fetch from Wikipedia
print("--- PULLING FROM WIKIPEDIA ---")
pages_content = {}
for title, filename in targets:
    r = wp_session.get(wp_api, params={
        'action': 'query', 'titles': title,
        'prop': 'revisions', 'rvprop': 'content',
        'rvslots': 'main', 'format': 'json', 'formatversion': '2'
    })
    pages = r.json().get('query', {}).get('pages', [])
    if not pages or 'missing' in pages[0] or 'revisions' not in pages[0]:
        print(f"FAILED to fetch {title} (missing on WP)")
        continue
    content = pages[0]['revisions'][0]['slots']['main']['content']
    out_path = os.path.join(templates_dir, filename)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(content)
    pages_content[title] = (out_path, content)
    print(f"Pulled {title} -> {filename} ({len(content)} chars)")

print(f"\nSuccessfully pulled {len(pages_content)} of {len(targets)} pages.")

# 2. Login to TALOD
print("\n--- LOGGING IN TO TALOD ---")
login_token_resp = ta_session.get(ta_api, params={'action':'query','meta':'tokens','type':'login','format':'json'})
login_token = login_token_resp.json()['query']['tokens']['logintoken']
login_res = ta_session.post(ta_api, data={
    'action': 'login',
    'lgname': config['wiki']['bot_username'],
    'lgpassword': config['wiki']['bot_password'],
    'lgtoken': login_token,
    'format': 'json'
})
login_status = login_res.json().get('login', {}).get('result', 'FAIL')
print("Login status:", login_status)
if login_status != 'Success':
    print("Login failed, aborting push!")
    sys.exit(1)

csrf_resp = ta_session.get(ta_api, params={'action':'query','meta':'tokens','format':'json'})
csrf_token = csrf_resp.json()['query']['tokens']['csrftoken']

# 3. Push to TALOD
print("\n--- PUSHING TO TALOD ---")
results = {}
for title, (filepath, content) in pages_content.items():
    summary = f"Imported {title} from Wikipedia (Requested move template and children)"
    resp = ta_session.post(ta_api, data={
        'action': 'edit',
        'title': title,
        'text': content,
        'summary': summary,
        'bot': True,
        'token': csrf_token,
        'format': 'json'
    }, timeout=180)
    res = resp.json()
    if 'edit' in res:
        revid = res['edit'].get('newrevid', res['edit'].get('result', '?'))
        print(f"OK: {title} pushed (revid {revid}, {len(content)} chars)")
        results[title] = {'status': 'OK', 'revid': revid, 'size': len(content)}
    else:
        print(f"FAIL: {title} -> {res}")
        results[title] = {'status': 'FAIL', 'error': res}
    time.sleep(0.5)

print("\n--- BATCH PUSH COMPLETED ---")
print(f"Successfully pushed: {sum(1 for r in results.values() if r['status'] == 'OK')} / {len(results)}")
