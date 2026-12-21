#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Upload Emblem of the Papal States SVG to TALOD wiki."""
import json
import requests
import sys

sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
USER_AGENT = "Takeru-Sync/1.1"

spec = {
    "local": r"B:\02_GIT CONNECTED\wiki\articles\Countries\Papal States\Emblem of the Papal States.svg",
    "wiki_name": "Emblem_of_the_Papal_States.svg",
    "comment": "Upload Emblem of the Papal States (auto-upload via Takeru)",
    "text": (
        "==Summary==\n"
        "Emblem of the Papal States - the crossed keys of St. Peter (one gold, one silver, "
        "tied with a red cord) beneath the Petran tiara, as borne on the flag of the Papal States.\n\n"
        "==Licensing==\n"
        "{{CC-BY-SA-3.0}}\n\n"
        "[[Category:Papal States]]\n"
    ),
}


def main():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        config = json.load(f)
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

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

    r = session.get(url, params={"action": "query", "meta": "tokens", "format": "json"}, timeout=30)
    r.raise_for_status()
    csrf_token = r.json()["query"]["tokens"]["csrftoken"]

    with open(spec["local"], "rb") as f:
        file_data = f.read()
    r = session.post(url, data={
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
        print(f"FAILED {spec['wiki_name']}: {result}")
        sys.exit(1)


if __name__ == "__main__":
    main()
