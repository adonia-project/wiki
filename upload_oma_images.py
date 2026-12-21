#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import os
import shutil
import requests
import sys

sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
USER_AGENT = "Takeru-Sync/1.1"

IMAGES = [
    {
        "source": r"C:\Users\Carl\.gemini\antigravity\brain\1fd0e162-54dd-43eb-96c6-5479d8ed2313\oma_asuka_radar_station_1792258256241.jpg",
        "local_copy": r"B:\02_GIT CONNECTED\wiki\OMA_Asuka_Radar_Station.jpg",
        "wiki_name": "OMA_Asuka_Radar_Station.jpg",
        "description": "High-altitude meteorological radar and volcanic surveillance station operated by the Okaiken Meteorological Agency on an alpine ridge in the Asuka Range, Ishijima.",
        "category": "Images of Okaiken"
    },
    {
        "source": r"C:\Users\Carl\.gemini\antigravity\brain\1fd0e162-54dd-43eb-96c6-5479d8ed2313\oma_coastal_observation_station_1792258272973.jpg",
        "local_copy": r"B:\02_GIT CONNECTED\wiki\OMA_Coastal_Observation_Station.jpg",
        "wiki_name": "OMA_Coastal_Observation_Station.jpg",
        "description": "Automated coastal weather and marine observation station of the Okaiken Meteorological Agency on a headland overlooking the Shendan Ocean.",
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
        shutil.copyfile(item["source"], item["local_copy"])
        print(f"Copied {item['source']} -> {item['local_copy']}")

        with open(item["local_copy"], "rb") as f:
            file_data = f.read()

        wikitext = (
            f"==Summary==\n"
            f"{item['description']}\n\n"
            f"==Licensing==\n"
            f"{{{{CC-BY-SA-3.0}}}}\n\n"
            f"[[Category:{item['category']}]]\n"
            f"[[Category:Okaiken Meteorological Agency]]\n"
        )

        print(f"Uploading {item['wiki_name']}...")
        r = session.post(url, data={
            "action": "upload",
            "filename": item["wiki_name"],
            "comment": f"Upload image for Okaiken Meteorological Agency: {item['wiki_name']}",
            "text": wikitext,
            "token": csrf_token,
            "format": "json",
            "ignorewarnings": "1",
        }, files={"file": (item["wiki_name"], file_data, "image/jpeg")}, timeout=120)
        res = r.json()
        upload_info = res.get("upload", {})
        if upload_info.get("result") == "Success":
            print(f"SUCCESS: Uploaded {item['wiki_name']}")
        else:
            print(f"Upload response for {item['wiki_name']}: {res}")

if __name__ == "__main__":
    main()
