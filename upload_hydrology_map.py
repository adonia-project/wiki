#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Upload hydrology map PNG to TALOD wiki."""
import json
import os
import requests
import sys

sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
USER_AGENT = "Takeru-Sync/1.1"
FILE_PATH = r"B:\02_GIT CONNECTED\wiki\articles\00_OKAIKEN Main Archives\GIS Data\Okaiken_hydrology_map.png"
WIKI_FILENAME = "Okaiken_hydrology_map.png"
WIKI_PAGE_TITLE = "File:Okaiken_hydrology_map.png"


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


def upload_file(session, config, csrf_token, local_path, wiki_filename, page_title, comment):
    with open(local_path, "rb") as f:
        file_data = f.read()

    r = session.post(config["wiki"]["url"], data={
        "action": "upload",
        "filename": wiki_filename,
        "comment": comment,
        "text": (
            "==Summary==\n"
            "Hydrology map of Okaiken showing the principal river systems and lakes. "
            "Derived from the national hydrological survey datasets: "
            "OKAIKEN_RIVERS_NAMED.gpkg and OKAIKEN_LAKES_NAMED.gpkg.\n\n"
            "==Licensing==\n"
            "{{CC-BY-SA-3.0}}\n\n"
            "[[Category:Maps of Okaiken]]\n"
            "[[Category:Hydrology of Okaiken]]\n"
        ),
        "token": csrf_token,
        "format": "json",
        "ignorewarnings": "1",
    }, files={"file": (wiki_filename, file_data, "image/png")}, timeout=120)
    r.raise_for_status()
    result = r.json()
    upload_info = result.get("upload", {})
    if upload_info.get("result") == "Success":
        print(f"Uploaded {wiki_filename}")
        print(json.dumps(upload_info, indent=2)[:500])
        return True
    elif upload_info.get("result") == "Warning":
        print(f"Warning: {upload_info.get('warnings')}")
        return False
    else:
        print(f"Upload result: {result}")
        return False


def main():
    config = load_config()
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    login(session, config)
    csrf_token = get_csrf_token(session, config)

    comment = "Hydrology map of Okaiken derived from national river and lake survey datasets (auto-upload via Takeru)"
    upload_file(session, config, csrf_token, FILE_PATH, WIKI_FILENAME, WIKI_PAGE_TITLE, comment)


if __name__ == "__main__":
    main()
