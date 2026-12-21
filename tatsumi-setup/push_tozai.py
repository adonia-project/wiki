import json
import requests

# Read credentials
with open(r"B:\02_GIT CONNECTED\wiki\sync_config.json", "r", encoding="utf-8") as f:
    config = json.load(f)

wiki_url = config["wiki"]["url"]
bot_username = config["wiki"]["bot_username"]
bot_password = config["wiki"]["bot_password"]

# Read the updated wiki text
with open(r"B:\02_GIT CONNECTED\wiki\tatsumi-setup\wiki_post_edit\Tozai_Line_Okami.mediawiki", "r", encoding="utf-8") as f:
    wiki_text = f.read()

# Session for cookie handling
session = requests.Session()

headers = {
    "User-Agent": "Takeru-Sync/1.0 (Letta Code)"
}

# Step 1: Login (get login token)
print("Step 1: Getting login token...")
login_token_params = {
    "action": "query",
    "meta": "tokens",
    "type": "login",
    "format": "json"
}
resp = session.post(wiki_url, data=login_token_params, headers=headers)
print("Login token response:", resp.status_code)
login_token = resp.json()["query"]["tokens"]["logintoken"]
print("Login token obtained")

# Step 2: Authenticate
print("Step 2: Logging in...")
login_params = {
    "action": "login",
    "lgname": bot_username,
    "lgpassword": bot_password,
    "lgtoken": login_token,
    "format": "json"
}
resp = session.post(wiki_url, data=login_params, headers=headers)
print("Login response:", resp.status_code, resp.json())

# Step 3: Get CSRF token
print("Step 3: Getting CSRF token...")
csrf_params = {
    "action": "query",
    "meta": "tokens",
    "format": "json"
}
resp = session.post(wiki_url, data=csrf_params, headers=headers)
print("CSRF token response:", resp.status_code)
csrf_token = resp.json()["query"]["tokens"]["csrftoken"]
print("CSRF token obtained")

# Step 4: Edit the page
print("Step 4: Editing page...")
edit_params = {
    "action": "edit",
    "title": "Tozai Line (Okami)",
    "text": wiki_text,
    "summary": "Updated infobox format, table format, transfers",
    "token": csrf_token,
    "format": "json"
}
resp = session.post(wiki_url, data=edit_params, headers=headers)
print("Edit response:", resp.status_code)
result = resp.json()
print(json.dumps(result, indent=2))

if "error" in result:
    print("ERROR:", result["error"])
else:
    print("SUCCESS: Page updated!")
