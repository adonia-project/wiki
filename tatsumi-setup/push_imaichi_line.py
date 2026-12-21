#!/usr/bin/env python3
"""
Push updated Imaichi Line article to TALOD Miraheze wiki.
"""

import json
import requests
import sys
import os

# Configuration
CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
ARTICLE_PATH = r"B:\02_GIT CONNECTED\wiki\tatsumi-setup\wiki_post_edit\Imaichi_Line.mediawiki"
WIKI_TITLE = "Imaichi Line"
EDIT_SUMMARY = "Updated infobox format, table format, transfers"
USER_AGENT = "Takeru-Sync/1.0 (Letta Code)"

# Load credentials
with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    config = json.load(f)

wiki_cfg = config["wiki"]
API_URL = wiki_cfg["url"]
BOT_USERNAME = wiki_cfg["bot_username"]
BOT_PASSWORD = wiki_cfg["bot_password"]

# Load article content
with open(ARTICLE_PATH, "r", encoding="utf-8") as f:
    article_content = f.read()

print(f"Loaded article: {len(article_content)} characters")
print(f"API URL: {API_URL}")
print(f"Bot user: {BOT_USERNAME}")
print(f"Wiki title: {WIKI_TITLE}")
print()

# Create session
session = requests.Session()
session.headers.update({"User-Agent": USER_AGENT})

# Step 1: Get login token
print("Step 1: Getting login token...")
resp = session.get(API_URL, params={
    "action": "query",
    "meta": "tokens",
    "type": "login",
    "format": "json"
})
resp.raise_for_status()
login_token = resp.json()["query"]["tokens"]["logintoken"]
print(f"  Login token obtained: {login_token[:20]}...")

# Step 2: Login
print("Step 2: Logging in...")
resp = session.post(API_URL, data={
    "action": "login",
    "lgname": BOT_USERNAME,
    "lgpassword": BOT_PASSWORD,
    "lgtoken": login_token,
    "format": "json"
})
resp.raise_for_status()
login_result = resp.json()
if login_result.get("login", {}).get("result") != "Success":
    print(f"  Login FAILED: {login_result}")
    sys.exit(1)
print("  Login successful!")

# Step 3: Get CSRF token
print("Step 3: Getting CSRF token...")
resp = session.get(API_URL, params={
    "action": "query",
    "meta": "tokens",
    "format": "json"
})
resp.raise_for_status()
csrf_token = resp.json()["query"]["tokens"]["csrftoken"]
print(f"  CSRF token obtained: {csrf_token[:20]}...")

# Step 4: Edit the page
print("Step 4: Pushing article to wiki...")
resp = session.post(API_URL, data={
    "action": "edit",
    "title": WIKI_TITLE,
    "text": article_content,
    "summary": EDIT_SUMMARY,
    "token": csrf_token,
    "format": "json",
    "bot": "1"
})
resp.raise_for_status()
edit_result = resp.json()
if edit_result.get("edit", {}).get("result") == "Success":
    print("  Edit successful!")
    print(f"  Page ID: {edit_result['edit'].get('pageid', 'N/A')}")
    print(f"  Old revision ID: {edit_result['edit'].get('oldrevid', 'N/A')}")
    print(f"  New revision ID: {edit_result['edit'].get('newrevid', 'N/A')}")
else:
    print(f"  Edit FAILED: {edit_result}")
    sys.exit(1)

print()
print("Done! Article pushed successfully.")
