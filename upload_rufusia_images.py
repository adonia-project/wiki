#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Upload the 10 Rufusia article images to TALOD wiki."""
import json
import os
import sys

import requests

sys.stdout.reconfigure(encoding="utf-8")

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
USER_AGENT = "Takeru-Sync/1.1"
IMGDIR = r"B:\02_GIT CONNECTED\wiki\articles\Countries\Rufusia\images"

FILES = [
    ("Rufusian War galleys.jpg", "War galleys off the Rufusian coast during the Rufusian War (8th century)"),
    ("White Cross Crusade fleet.jpg", "The White Cross Crusade fleet departs the Rufusian coast, 1199"),
    ("Rufusian independence 1568.jpg", "Independence celebrations in Segusio's harbor, 1568"),
    ("Rufusian merchant galleons.jpg", "A Rufusian merchant convoy under sail, 17th century"),
    ("Steam packets in Segusio.jpg", "Steam packets in Segusio harbor, c. 1880"),
    ("Rufusian convoy escort.jpg", "A Rufusian escort vessel shepherding a convoy, 1943"),
    ("Rufusian Desert.jpg", "The Rufusian Desert, the red interior that gave the country its name"),
    ("Port of Segusio.jpg", "The container terminal of Segusio"),
    ("Cathedral of Segusio.jpg", "The Cathedral of Segusio"),
    ("Regatta of the Marine.jpg", "Traditional lateen-sailed boats racing off the Mariné"),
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


def main():
    config = load_config()
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    login(session, config)
    csrf_token = get_csrf_token(session, config)

    ok = True
    for fname, desc in FILES:
        local = os.path.join(IMGDIR, fname)
        wiki_name = fname.replace(" ", "_")
        with open(local, "rb") as f:
            file_data = f.read()
        text = (f"==Summary==\n{desc} — article image for [[Rufusia]].\n\n"
                f"==Licensing==\n{{{{CC-BY-SA-3.0}}}}\n\n[[Category:Rufusia]]\n")
        r = session.post(config["wiki"]["url"], data={
            "action": "upload",
            "filename": wiki_name,
            "comment": f"Upload {fname} (article image via Takeru)",
            "text": text,
            "token": csrf_token,
            "format": "json",
            "ignorewarnings": "1",
        }, files={"file": (wiki_name, file_data, "image/jpeg")}, timeout=180)
        r.raise_for_status()
        result = r.json()
        if result.get("upload", {}).get("result") == "Success":
            print(f"Uploaded {wiki_name}")
        else:
            ok = False
            print(f"FAILED {wiki_name}: {result}")
            break
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
