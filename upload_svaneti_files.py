#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Upload Svaneti assets (flag/seal/globe/content images), push article + country data template, verify."""
import json
import requests
import sys

sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
USER_AGENT = "Takeru-Sync/1.1"
BASE = r"B:\02_GIT CONNECTED\wiki\articles\Countries\Svaneti"

FILES = [
    ("Flag of Svaneti.svg", "image/svg+xml",
     "==Summary==\nFlag of Svaneti — green field with twelve gold stars and three crossed gold arrows. Green for the high valleys, the twelve stars for the historic clans, the arrows for the watchtowers and the readiness of the hearth.\n\n==Licensing==\n{{CC-BY-SA-3.0}}\n\n[[Category:Svaneti]]\n[[Category:Flags]]\n"),
    ("Seal of Svaneti.png", "image/png",
     "==Summary==\nSeal of Svaneti — gold watchtower before Mount Fiorio on a green disc, crossed gold arrows below, ring of twelve gold stars.\n\n==Licensing==\n{{CC-BY-SA-3.0}}\n\n[[Category:Svaneti]]\n[[Category:Coats of arms]]\n"),
    ("Location of Svaneti.svg", "image/svg+xml",
     "==Summary==\nLocation of Svaneti — orthographic globe locator map of Adonia with Svaneti highlighted.\n\n==Licensing==\n{{CC-BY-SA-3.0}}\n\n[[Category:Svaneti]]\n[[Category:Maps]]\n"),
]

IMAGES = [
    ("adygekale_skyline.jpg", "Adygekale skyline with the Fiorio range behind."),
    ("svaneti_towers.jpg", "Medieval watchtowers in a high valley village of northern Svaneti."),
    ("mount_fiorio.jpg", "Mount Fiorio (5,620 m), highest peak of Svaneti and the eastern Dinarides."),
    ("mtkavari_valley.jpg", "The Mtkavari valley on the southern plains of Svaneti."),
    ("qvevri_wine.jpg", "Amphora wine cellar in the western valleys of Svaneti."),
    ("transhumance.jpg", "Shepherds on the spring transhumance in the high country of Svaneti."),
    ("supra_feast.jpg", "A Svanetian feast table with the toastmaster raising a glass."),
    ("khabl_smelter.jpg", "The Khabl aluminum smelter in the Mtkavari valley."),
]
for fname, desc in IMAGES:
    FILES.append((fname, "image/jpeg",
        "==Summary==\n" + desc + "\n\n==Licensing==\n{{CC-BY-SA-3.0}}\n\n[[Category:Svaneti]]\n[[Category:Images]]\n"))


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def login(session, config):
    url = config["wiki"]["url"]
    r = session.get(url, params={"action": "query", "meta": "tokens", "type": "login", "format": "json"}, timeout=30)
    r.raise_for_status()
    r = session.post(url, data={"action": "login", "lgname": config["wiki"]["bot_username"],
        "lgpassword": config["wiki"]["bot_password"], "lgtoken": r.json()["query"]["tokens"]["logintoken"],
        "format": "json"}, timeout=30)
    r.raise_for_status()
    data = r.json()
    if data.get("login", {}).get("result") != "Success":
        raise RuntimeError("Login failed: " + str(data))
    print("Logged in as", data["login"]["lgusername"])


def get_csrf(session, config):
    r = session.get(config["wiki"]["url"], params={"action": "query", "meta": "tokens", "format": "json"}, timeout=30)
    r.raise_for_status()
    return r.json()["query"]["tokens"]["csrftoken"]


def main():
    config = load_config()
    s = requests.Session()
    s.headers.update({"User-Agent": USER_AGENT})
    login(s, config)
    csrf = get_csrf(s, config)
    ok = True
    for fname, mime, text in FILES:
        with open(BASE + "\\" + fname, "rb") as f:
            data = f.read()
        wiki_name = fname.replace(" ", "_")
        r = s.post(config["wiki"]["url"], data={"action": "upload", "filename": wiki_name,
            "comment": "Upload " + fname + " (auto-upload via Takeru)", "text": text,
            "token": csrf, "format": "json", "ignorewarnings": "1"},
            files={"file": (wiki_name, data, mime)}, timeout=300)
        r.raise_for_status()
        result = r.json()
        if result.get("upload", {}).get("result") == "Success":
            print("Uploaded", wiki_name)
        else:
            ok = False
            print("FAILED", wiki_name, ":", result)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
