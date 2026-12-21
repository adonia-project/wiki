#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Upload Papal States flag + location map SVGs to TALOD wiki."""
import json
import requests
import sys

sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
USER_AGENT = "Takeru-Sync/1.1"

FILES = [
    {
        "local": r"B:\02_GIT CONNECTED\wiki\articles\Countries\Papal States\Flag_of_Papal_States.svg",
        "wiki_name": "Flag_of_Papal_States.svg",
        "comment": "Upload Flag of the Papal States (auto-upload via Takeru)",
        "text": (
            "==Summary==\n"
            "Flag of the Papal States (''il Gonfalone delle Chiavi'') - vertical bicolour, "
            "white at the hoist and gold at the fly, with the crossed keys of St. Peter "
            "(one gold, one silver, tied with a red cord) beneath the Petran tiara. "
            "Traditional from the 14th century, standardised 1929.\n\n"
            "==Licensing==\n"
            "{{CC-BY-SA-3.0}}\n\n"
            "[[Category:Papal States]]\n"
            "[[Category:Flags]]\n"
        ),
    },
    {
        "local": r"B:\02_GIT CONNECTED\wiki\articles\Countries\Papal States\Location of Papal States.svg",
        "wiki_name": "Location_of_Papal_States.svg",
        "comment": "Upload Location of Papal States map (auto-upload via Takeru)",
        "text": (
            "==Summary==\n"
            "Location of Papal States - orthographic globe locator map of Adonia with the Papal States highlighted.\n\n"
            "==Licensing==\n"
            "{{CC-BY-SA-3.0}}\n\n"
            "[[Category:Papal States]]\n"
            "[[Category:Maps]]\n"
        ),
    },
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
    for spec in FILES:
        with open(spec["local"], "rb") as f:
            file_data = f.read()
        r = session.post(config["wiki"]["url"], data={
            "action": "upload",
            "filename": spec["wiki_name"],
            "comment": spec["comment"],
            "text": spec["text"],
            "token": csrf_token,
            "format": "json",
            "ignorewarnings": "1",
        }, files={"file": (spec["wiki_name"], file_data, "image/svg+xml")}, timeout=180)
        r.raise_for_status()
        result = r.json()
        upload_info = result.get("upload", {})
        if upload_info.get("result") == "Success":
            print(f"Uploaded {spec['wiki_name']}")
        else:
            ok = False
            print(f"FAILED {spec['wiki_name']}: {result}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
