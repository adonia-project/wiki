import requests
import json

# Load credentials
with open(r"B:\02_GIT CONNECTED\wiki\sync_config.json", "r", encoding="utf-8") as f:
    config = json.load(f)

wiki_url = config["wiki"]["url"]
bot_username = config["wiki"]["bot_username"]
bot_password = config["wiki"]["bot_password"]

# Load the updated article content
with open(r"B:\02_GIT CONNECTED\wiki\tatsumi-setup\wiki_pre_edit\Nankō_Port_Town_Line_updated.mediawiki", "r", encoding="utf-8") as f:
    content = f.read()

session = requests.Session()
session.headers.update({"User-Agent": "Takeru-Sync/1.0 (Letta Code)"})

# Step 1: Get login token
print("Fetching login token...")
resp = session.get(wiki_url, params={
    "action": "query",
    "meta": "tokens",
    "type": "login",
    "format": "json"
})
print(f"Login token response: {resp.status_code}")
login_token = resp.json()["query"]["tokens"]["logintoken"]
print(f"Login token obtained: {login_token[:20]}...")

# Step 2: Login
print("Logging in...")
resp = session.post(wiki_url, data={
    "action": "login",
    "lgname": bot_username,
    "lgpassword": bot_password,
    "lgtoken": login_token,
    "format": "json"
})
login_result = resp.json()
print(f"Login result: {login_result}")
if login_result.get("login", {}).get("result") != "Success":
    print("Login failed!")
    exit(1)
print("Login successful!")

# Step 3: Get CSRF token
print("Fetching CSRF token...")
resp = session.get(wiki_url, params={
    "action": "query",
    "meta": "tokens",
    "format": "json"
})
csrf_token = resp.json()["query"]["tokens"]["csrftoken"]
print(f"CSRF token obtained: {csrf_token[:20]}...")

# Step 4: Edit the page
print("Pushing article to wiki...")
title = "Nankō Port Town Line"
edit_summary = "Updated infobox format, table format, transfers"

resp = session.post(wiki_url, data={
    "action": "edit",
    "title": title,
    "text": content,
    "summary": edit_summary,
    "token": csrf_token,
    "format": "json",
    "bot": True
})
edit_result = resp.json()
print(f"Edit result: {json.dumps(edit_result, indent=2)}")

if "edit" in edit_result and edit_result["edit"].get("result") == "Success":
    print(f"\nSUCCESS! Article '{title}' has been updated.")
    print(f"Page ID: {edit_result['edit'].get('pageid')}")
    print(f"Old revision ID: {edit_result['edit'].get('oldrevid')}")
    print(f"New revision ID: {edit_result['edit'].get('newrevid')}")
else:
    print(f"\nFAILED! Edit was not successful.")
    print(f"Full response: {json.dumps(edit_result, indent=2)}")
