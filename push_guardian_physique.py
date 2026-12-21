#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Push Guardian Physique article to TALOD."""
import json
import requests
import sys

sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
USER_AGENT = "Takeru-Sync/1.1"
FILE_PATH = r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Culture\Guardian Physique.mediawiki"
TITLE = "Guardian Physique"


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


def main():
    config = load_config()
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    login(session, config)
    csrf_token = get_csrf_token(session, config)

    with open(FILE_PATH, "r", encoding="utf-8") as f:
        text = f.read()

    r = session.post(config["wiki"]["url"], data={
        "action": "edit",
        "title": TITLE,
        "text": text,
        "summary": "Sync Guardian Physique article (auto-push via Takeru)",
        "bot": "1",
        "token": csrf_token,
        "format": "json",
    }, timeout=120)
    r.raise_for_status()
    result = r.json()
    edit_info = result.get("edit", {})
    if edit_info.get("result") == "Success":
        print(f"Pushed {TITLE} (revid {edit_info.get('newrevid')})")
    elif "error" in result:
        print(f"Error: {result['error']}")
    else:
        print(f"Unexpected result: {result}")


if __name__ == "__main__":
    main()
