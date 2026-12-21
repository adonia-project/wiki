#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import os
import requests
import sys

sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
USER_AGENT = "Takeru-Sync/1.1"

IMAGES = [
    {
        "file_path": r"B:\02_GIT CONNECTED\wiki\Typhoon_Okaiken_Satellite.jpg",
        "wiki_name": "Typhoon_Okaiken_Satellite.jpg",
        "description": "True-color meteorological satellite imagery of a mature Category 4 tropical cyclone churning over the Sanese archipelago in the South Shendan Ocean.",
        "category": "Images of Okaiken"
    },
    {
        "file_path": r"B:\02_GIT CONNECTED\wiki\Typhoon_Landfall_Kagami_Coast.jpg",
        "wiki_name": "Typhoon_Landfall_Kagami_Coast.jpg",
        "description": "Severe storm surge waves crashing against concrete coastal seawalls and tetrapods during a typhoon landfall in Kagami Prefecture, Okaiken.",
        "category": "Images of Okaiken"
    }
]

def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def main():
    config = load_config()
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

    url = config["wiki"]["url"]
    r = session.get(url, params={"action": "query", "meta": "tokens", "type": "login", "format": "json"}, timeout=30)
    login_token = r.json()["query"]["tokens"]["logintoken"]
    r = session.post(url, data={
        "action": "login",
        "lgname": config["wiki"]["bot_username"],
        "lgpassword": config["wiki"]["bot_password"],
        "lgtoken": login_token,
        "format": "json",
    }, timeout=30)
    data = r.json()
    if data.get("login", {}).get("result") != "Success":
        raise RuntimeError(f"Login failed: {data}")
    print(f"Logged in as {data['login']['lgusername']}")

    csrf_resp = session.get(url, params={"action": "query", "meta": "tokens", "format": "json"}, timeout=30)
    csrf_token = csrf_resp.json()["query"]["tokens"]["csrftoken"]

    for item in IMAGES:
        file_path = item["file_path"]
        if not os.path.exists(file_path):
            print(f"File not found: {file_path}, skipping...")
            continue

        wiki_name = item["wiki_name"]
        file_size = os.path.getsize(file_path)
        print(f"\nUploading {wiki_name} ({file_size} bytes)...")

        page_text = f"{item['description']}\n\n[[Category:{item['category']}]]"

        with open(file_path, "rb") as f:
            files = {
                "file": (wiki_name, f, "image/png")
            }
            upload_data = {
                "action": "upload",
                "filename": wiki_name,
                "text": page_text,
                "comment": f"Upload {wiki_name} for Typhoons in Okaiken article",
                "token": csrf_token,
                "ignorewarnings": 1,
                "format": "json"
            }
            up_resp = session.post(url, data=upload_data, files=files, timeout=120)
            up_res = up_resp.json()
            if "upload" in up_res:
                print(f"Upload successful: {up_res['upload'].get('result')} -> {up_res['upload'].get('filename')}")
            else:
                print(f"Upload error: {up_res}")

if __name__ == "__main__":
    main()
