#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Upload Meleto flag + location map SVGs to TALOD wiki."""
import json
import requests
import sys

sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
USER_AGENT = "Takeru-Sync/1.1"

FILES = [
    {
        "local": r"B:\02_GIT CONNECTED\wiki\articles\Countries\Meleto\Flag_of_Meleto.svg",
        "wiki_name": "Flag_of_Meleto.svg",
        "comment": "Upload Flag of Meleto (auto-upload via Takeru)",
        "text": (
            "==Summary==\n"
            "Flag of Meleto (''el Verd-Blu'') — horizontal bicolour, green over blue. "
            "Green for the Colli Meletoti (the hills and olive groves of the interior), "
            "blue for the Bay of Meleto and the Mesogean. Raised by the hill-town levies "
            "at the secession of 1561, standardised 1952.\n\n"
            "==Licensing==\n"
            "{{CC-BY-SA-3.0}}\n\n"
            "[[Category:Meleto]]\n"
            "[[Category:Flags]]\n"
        ),
    },
    {
        "local": r"B:\02_GIT CONNECTED\wiki\articles\Countries\Meleto\Location of Meleto.svg",
        "wiki_name": "Location_of_Meleto.svg",
        "comment": "Upload Location of Meleto map (auto-upload via Takeru)",
        "text": (
            "==Summary==\n"
            "Location of Meleto — orthographic globe locator map of Adonia with Meleto highlighted.\n\n"
            "==Licensing==\n"
            "{{CC-BY-SA-3.0}}\n\n"
            "[[Category:Meleto]]\n"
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
