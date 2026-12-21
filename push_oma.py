#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import requests
import sys

sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
USER_AGENT = "Takeru-Sync/1.1"
ARTICLE_PATH = r"B:\02_GIT CONNECTED\wiki\articles\Okaiken Meteorological Agency.mediawiki"
TITLE = "Okaiken Meteorological Agency"
SUMMARY = "Create Okaiken Meteorological Agency article (national meteorological, seismological, and oceanographic agency; MLIT external bureau)"

def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def main():
    config = load_config()
    s = requests.Session()
    s.headers.update({"User-Agent": USER_AGENT})

    url = config["wiki"]["url"]
    print("Logging into TALOD wiki...")
    r = s.get(url, params={"action": "query", "meta": "tokens", "type": "login", "format": "json"}, timeout=30)
    login_token = r.json()["query"]["tokens"]["logintoken"]

    r = s.post(url, data={
        "action": "login",
        "lgname": config["wiki"]["bot_username"],
        "lgpassword": config["wiki"]["bot_password"],
        "lgtoken": login_token,
        "format": "json"
    }, timeout=30)
    data = r.json()
    if data.get("login", {}).get("result") != "Success":
        raise RuntimeError("Login failed: " + str(data))
    print("Logged in as:", data["login"]["lgusername"])

    csrf_resp = s.get(url, params={"action": "query", "meta": "tokens", "format": "json"}, timeout=30)
    csrf_token = csrf_resp.json()["query"]["tokens"]["csrftoken"]

    # Verify existing status
    r = s.get(url, params={"action": "query", "titles": TITLE, "prop": "revisions", "rvprop": "content", "rvslots": "main", "format": "json"}, timeout=30)
    pages = r.json()["query"]["pages"]
    first_page = list(pages.values())[0]
    if "missing" not in first_page:
        print(f"Warning: Page {TITLE} already exists! Rev ID: {first_page.get('revisions', [{}])[0].get('revid')}")

    with open(ARTICLE_PATH, "r", encoding="utf-8") as f:
        article_text = f.read()

    print(f"Pushing {TITLE} ({len(article_text)} characters)...")
    edit_resp = s.post(url, data={
        "action": "edit",
        "title": TITLE,
        "text": article_text,
        "summary": SUMMARY,
        "token": csrf_token,
        "format": "json"
    }, timeout=60)
    res = edit_resp.json()
    if "edit" in res and res["edit"].get("result") == "Success":
        print(f"SUCCESS: {TITLE} created/updated with revid: {res['edit'].get('newrevid')}")
    else:
        print(f"FAILED: {res}")

if __name__ == "__main__":
    main()
