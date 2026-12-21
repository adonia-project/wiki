#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Push List of lakes, Hydrology, and Geography updates to TALOD."""
import json
import os
import sys
import time
import requests

sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
USER_AGENT = "Takeru-Sync/1.0"

EDITIONS = [
    (
        r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\List of lakes of Okaiken.mediawiki",
        "List of lakes of Okaiken",
    ),
    (
        r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\Hydrology of Okaiken.mediawiki",
        "Hydrology of Okaiken",
    ),
    (
        r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\Geography of Okaiken.mediawiki",
        "Geography of Okaiken",
    ),
]


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def login(session, config):
    url = config["wiki"]["url"]
    r = session.get(url, params={"action": "query", "meta": "tokens", "type": "login", "format": "json"}, timeout=30)
    r.raise_for_status()
    login_token = r.json()["query"]["tokens"]["logintoken"]
    r = session.post(url, data={
        "action": "login",
        "lgname": config["wiki"]["bot_username"],
        "lgpassword": config["wiki"]["bot_password"],
        "lgtoken": login_token,
        "format": "json",
    }, timeout=30)
    r.raise_for_status()
    data = r.json()
    if data.get("login", {}).get("result") != "Success":
        raise RuntimeError(f"Login failed: {data}")
    print(f"Logged in as {data['login']['lgusername']}")


def get_csrf_token(session, config):
    r = session.get(config["wiki"]["url"], params={"action": "query", "meta": "tokens", "format": "json"}, timeout=30)
    r.raise_for_status()
    return r.json()["query"]["tokens"]["csrftoken"]


def fetch_page_content(session, config, title):
    r = session.get(config["wiki"]["url"], params={
        "action": "query",
        "prop": "revisions",
        "rvprop": "content|ids",
        "rvslots": "main",
        "titles": title,
        "format": "json",
    }, timeout=30)
    r.raise_for_status()
    pages = r.json()["query"]["pages"]
    for page_id, page in pages.items():
        if page_id == "-1":
            return None, None
        rev = page.get("revisions", [{}])[0]
        return rev.get("slots", {}).get("main", {}).get("*"), rev.get("revid")
    return None, None


def push_file(session, config, csrf_token, local_path, title):
    with open(local_path, "r", encoding="utf-8") as f:
        local_text = f.read()

    existing, revid = fetch_page_content(session, config, title)
    if existing is not None and local_text == existing:
        print(f"  NO CHANGE  {title}")
        return True, None

    summary = "Created via Takeru" if existing is None else "Updated via Takeru"
    r = session.post(config["wiki"]["url"], data={
        "action": "edit",
        "title": title,
        "text": local_text,
        "bot": "True",
        "summary": summary,
        "token": csrf_token,
        "format": "json",
    }, timeout=120)
    r.raise_for_status()
    result = r.json()
    if result.get("edit", {}).get("result") != "Success":
        raise RuntimeError(f"Edit failed for {title}: {result}")
    new_revid = result["edit"].get("newrevid")
    print(f"  PUSHED     {title} -> revid {new_revid}")
    return True, new_revid


def main():
    config = load_config()
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    login(session, config)
    csrf_token = get_csrf_token(session, config)

    for local_path, title in EDITIONS:
        print(f"Pushing {title}...")
        push_file(session, config, csrf_token, local_path, title)
        time.sleep(3)


if __name__ == "__main__":
    main()
