#!/usr/bin/env python3
"""Push updated Miyoshi Line article to TALOD Miraheze wiki."""

import json
import requests
import sys

# Load credentials
config_path = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
with open(config_path, "r", encoding="utf-8") as f:
    config = json.load(f)

wiki_url = config["wiki"]["url"]
username = config["wiki"]["bot_username"]
password = config["wiki"]["bot_password"]

# Load the updated article
article_path = r"B:\02_GIT CONNECTED\wiki\tatsumi-setup\Miyoshi_Line_updated.mediawiki"
with open(article_path, "r", encoding="utf-8") as f:
    article_content = f.read()

print(f"Article length: {len(article_content)} characters")

# Create session
session = requests.Session()
session.headers.update({"User-Agent": "Takeru-Sync/1.0 (Letta Code auto-sync)"})

# Step 1: Login token
print("Fetching login token...")
params = {
    "action": "query",
    "meta": "tokens",
    "type": "login",
    "format": "json"
}
resp = session.get(wiki_url, params=params)
resp.raise_for_status()
login_token = resp.json()["query"]["tokens"]["logintoken"]
print(f"Login token obtained: {login_token[:20]}...")

# Step 2: Login
print("Logging in...")
login_params = {
    "action": "login",
    "lgname": username,
    "lgpassword": password,
    "lgtoken": login_token,
    "format": "json"
}
resp = session.post(wiki_url, data=login_params)
resp.raise_for_status()
login_result = resp.json()
if login_result["login"]["result"] != "Success":
    print(f"Login failed: {login_result}")
    sys.exit(1)
print("Login successful!")

# Step 3: Get CSRF token
print("Fetching CSRF token...")
params = {
    "action": "query",
    "meta": "tokens",
    "format": "json"
}
resp = session.get(wiki_url, params=params)
resp.raise_for_status()
csrf_token = resp.json()["query"]["tokens"]["csrftoken"]
print(f"CSRF token obtained: {csrf_token[:20]}...")

# Step 4: Push the article
print("Pushing article to wiki...")
edit_params = {
    "action": "edit",
    "title": "Miyoshi Line",
    "text": article_content,
    "summary": "Updated station transfers and stripped tag suffixes",
    "token": csrf_token,
    "format": "json",
    "bot": "1"
}
resp = session.post(wiki_url, data=edit_params)
resp.raise_for_status()
edit_result = resp.json()
if "edit" in edit_result and edit_result["edit"]["result"] == "Success":
    print(f"Edit successful! Page ID: {edit_result['edit'].get('pageid', 'unknown')}")
    print(f"Content length: {edit_result['edit'].get('contentlen', 'unknown')} bytes")
    old_revid = edit_result['edit'].get('oldrevid', 'none')
    new_revid = edit_result['edit'].get('newrevid', 'none')
    print(f"Old revision: {old_revid}")
    print(f"New revision: {new_revid}")
else:
    print(f"Edit failed: {edit_result}")
    sys.exit(1)

print("\nDone! Miyoshi Line article has been updated on TALOD Miraheze.")
