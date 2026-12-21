#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Upload a single image to TALOD wiki."""
import json
import requests
import sys

sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
USER_AGENT = "Takeru-Sync/1.1"
LOCAL_PATH = r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Culture\Guardian_Physique_Most_Muscular_Stage_converted.jpg"
WIKI_FILENAME = "Guardian_Physique_Most_Muscular_Stage.jpg"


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

    with open(LOCAL_PATH, "rb") as f:
        file_data = f.read()

    text = (
        "==Summary==\n"
        "Illustration for the Guardian Physique article: Most Muscular Stage. "
        "Part of the cultural documentation for Okaiken.\n\n"
        "==Licensing==\n"
        "{{CC-BY-SA-3.0}}\n\n"
        "[[Category:Guardian Physique]]\n"
        "[[Category:Culture of Okaiken]]\n"
        "[[Category:Images of Okaiken]]\n"
    )

    r = session.post(config["wiki"]["url"], data={
        "action": "upload",
        "filename": WIKI_FILENAME,
        "comment": "Upload Guardian Physique image: Most Muscular Stage (auto-upload via Takeru)",
        "text": text,
        "token": csrf_token,
        "format": "json",
        "ignorewarnings": "1",
    }, files={"file": (WIKI_FILENAME, file_data, "image/jpeg")}, timeout=120)
    r.raise_for_status()
    result = r.json()
    upload_info = result.get("upload", {})
    if upload_info.get("result") == "Success":
        print(f"Uploaded {WIKI_FILENAME}")
    else:
        print(f"Failed: {result}")


if __name__ == "__main__":
    main()
