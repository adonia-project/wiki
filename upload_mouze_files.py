#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Upload Mouze flag + location map SVGs to TALOD wiki."""
import json
import requests
import sys

sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
USER_AGENT = "Takeru-Sync/1.1"

FILES = [
    {
        "local": r"B:\02_GIT CONNECTED\wiki\articles\Countries\Mouze\Flag_of_Mouze.svg",
        "wiki_name": "Flag_of_Mouze.svg",
        "comment": "Upload Flag of Mouze (auto-upload via Takeru)",
        "text": (
            "==Summary==\n"
            "Flag of Mouze (''le Diamant'') - a white four-pointed diamond on a deep blue field. "
            "The white diamond is the delta of the Mouze, the rhombus of firm land the river built, "
            "held above the blue of the sea; the old watermark of the delta towns' dike boards. "
            "Raised as the ducal ensign at the investiture of Henri I of Beaurivage in 1755, "
            "banned during the Kastrunetan occupation of 1942-1947, standardised by law in 1948.\n\n"
            "==Licensing==\n"
            "{{CC-BY-SA-3.0}}\n\n"
            "[[Category:Mouze]]\n"
            "[[Category:Flags]]\n"
        ),
    },
    {
        "local": r"B:\02_GIT CONNECTED\wiki\articles\Countries\Mouze\Location of Mouze.svg",
        "wiki_name": "Location_of_Mouze.svg",
        "comment": "Upload Location of Mouze map (auto-upload via Takeru)",
        "text": (
            "==Summary==\n"
            "Location of Mouze - orthographic globe locator map of Adonia with Mouze highlighted.\n\n"
            "==Licensing==\n"
            "{{CC-BY-SA-3.0}}\n\n"
            "[[Category:Mouze]]\n"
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


def upload_file(session, config, token, entry):
    url = config["wiki"]["url"]
    with open(entry["local"], "rb") as fh:
        files = {"file": (entry["wiki_name"], fh, "image/svg+xml")}
        data = {
            "action": "upload",
            "filename": entry["wiki_name"],
            "comment": entry["comment"],
            "text": entry["text"],
            "ignorewarnings": "1",
            "token": token,
            "format": "json",
        }
        r = session.post(url, data=data, files=files, timeout=120)
    r.raise_for_status()
    result = r.json()
    if "error" in result:
        print(f"ERROR {entry['wiki_name']}: {result['error']}")
        return False
    print(f"OK {entry['wiki_name']}: {result.get('upload', {}).get('result', '?')}")
    return True


def main():
    config = load_config()
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    login(session, config)
    token = get_csrf_token(session, config)
    ok = True
    for entry in FILES:
        ok = upload_file(session, config, token, entry) and ok
    print("ALL DONE" if ok else "SOME UPLOADS FAILED")


if __name__ == "__main__":
    main()
