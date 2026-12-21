#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Push updated hydrology articles to TALOD."""
import json
import os
import requests
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
USER_AGENT = "Takeru-Sync/1.1"

ARTICLES = [
    (r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\List of lakes of Okaiken.mediawiki", "List of lakes of Okaiken"),
    (r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\Hydrology of Okaiken.mediawiki", "Hydrology of Okaiken"),
    (r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Geography\Geography of Okaiken.mediawiki", "Geography of Okaiken"),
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


def push_article(session, config, csrf_token, file_path, title):
    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()

    r = session.post(config["wiki"]["url"], data={
        "action": "edit",
        "title": title,
        "text": text,
        "summary": "Updated to use SVG hydrology map (auto-push via Takeru)",
        "bot": "1",
        "token": csrf_token,
        "format": "json",
    }, timeout=120)
    r.raise_for_status()
    result = r.json()
    edit_info = result.get("edit", {})
    if edit_info.get("result") == "Success":
        new_revid = edit_info.get("newrevid")
        print(f"Pushed {title} (revid {new_revid})")
        return True
    elif "error" in result:
        print(f"Error pushing {title}: {result['error']}")
        return False
    else:
        print(f"Unexpected result for {title}: {result}")
        return False


def main():
    config = load_config()
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    login(session, config)
    csrf_token = get_csrf_token(session, config)

    for file_path, title in ARTICLES:
        if not os.path.exists(file_path):
            print(f"File not found: {file_path}")
            continue
        push_article(session, config, csrf_token, file_path, title)
        if file_path != ARTICLES[-1][1]:
            time.sleep(5)


if __name__ == "__main__":
    main()
