#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Upload Guardian Physique image set to TALOD wiki."""
import json
import os
import requests
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
USER_AGENT = "Takeru-Sync/1.1"

IMAGE_DIR = r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Culture"
FILES = [
    "Guardian_Physique_Tropical_Training.jpg",
    "Guardian_Physique_Goriki_Log_Lift.jpg",
    "Guardian_Physique_Incline_Press_Closeup.jpg",
    "Guardian_Physique_Iron_Body_Center.jpg",
    "Guardian_Physique_Iron_Table_Meals.jpg",
    "Guardian_Physique_Most_Muscular_Stage.jpg",
    "Guardian_Physique_Motonobu_Log_Lift.jpg",
    "Guardian_Physique_Motosuke_Writing.jpg",
    "Guardian_Physique_Nio_Statue_Closeup.jpg",
    "Guardian_Physique_Sengoku_River_Training.jpg",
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


def upload_file(session, config, csrf_token, local_path, wiki_filename):
    with open(local_path, "rb") as f:
        file_data = f.read()

    caption = wiki_filename.replace("Guardian_Physique_", "").replace("_", " ").replace(".jpg", "")
    text = (
        "==Summary==\n"
        f"Illustration for the Guardian Physique article: {caption}. "
        "Part of the cultural documentation for Okaiken.\n\n"
        "==Licensing==\n"
        "{{CC-BY-SA-3.0}}\n\n"
        "[[Category:Guardian Physique]]\n"
        "[[Category:Culture of Okaiken]]\n"
        "[[Category:Images of Okaiken]]\n"
    )

    r = session.post(config["wiki"]["url"], data={
        "action": "upload",
        "filename": wiki_filename,
        "comment": f"Upload Guardian Physique image: {caption} (auto-upload via Takeru)",
        "text": text,
        "token": csrf_token,
        "format": "json",
        "ignorewarnings": "1",
    }, files={"file": (wiki_filename, file_data, "image/jpeg")}, timeout=120)
    r.raise_for_status()
    result = r.json()
    upload_info = result.get("upload", {})
    if upload_info.get("result") == "Success":
        print(f"  Uploaded {wiki_filename}")
        return True
    else:
        print(f"  Failed {wiki_filename}: {result}")
        return False


def main():
    config = load_config()
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    login(session, config)
    csrf_token = get_csrf_token(session, config)

    for filename in FILES:
        local_path = os.path.join(IMAGE_DIR, filename)
        if not os.path.exists(local_path):
            print(f"  File not found: {local_path}")
            continue
        upload_file(session, config, csrf_token, local_path, filename)
        if filename != FILES[-1]:
            time.sleep(5)


if __name__ == "__main__":
    main()
