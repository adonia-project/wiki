#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Upload the 12 Pavia article JPEGs to TALOD wiki."""
import json
import os
import sys

import requests

sys.stdout.reconfigure(encoding="utf-8")

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
IMG_DIR = r"B:\02_GIT CONNECTED\wiki\articles\Countries\Pavia\images"
USER_AGENT = "Takeru-Sync/1.1"

FILES = [
    "Hundred Castles of Pavia.jpg",
    "Pavian soldiers in the Cresta Bianca 1943.jpg",
    "Cresta Bianca panorama.jpg",
    "Bianco River valley.jpg",
    "Royal Palace of Montecroce.jpg",
    "Alpeggi cheese making.jpg",
    "Train in the Bianco valley.jpg",
    "Montecroce panorama.jpg",
    "Valverde Pavia.jpg",
    "Giostra della Montagna.jpg",
    "Gran Monastero di Montecroce.jpg",
    "Pavian mountain cuisine.jpg",
]

SUMMARIES = {
    "Hundred Castles of Pavia.jpg": "One of the Hundred Castles guarding the high passes of Pavia.",
    "Pavian soldiers in the Cresta Bianca 1943.jpg": "Pavian mountain troops in the Cresta Bianca during the Great Adonian War, 1943.",
    "Cresta Bianca panorama.jpg": "The Cresta Bianca range rising above the high pastures of Pavia.",
    "Bianco River valley.jpg": "The Bianco River valley, draining north toward Echia's Russo basin.",
    "Royal Palace of Montecroce.jpg": "The Royal Palace of Montecroce, seat of the House of Montforte.",
    "Alpeggi cheese making.jpg": "Cheese-making in an alpeggio hut in Pavia.",
    "Train in the Bianco valley.jpg": "A train on the Echia–Sarta corridor in the Bianco valley.",
    "Montecroce panorama.jpg": "Montecroce, the capital of Pavia, filling its high valley.",
    "Valverde Pavia.jpg": "Valverde, the Sartan-flavoured southern city of Pavia.",
    "Giostra della Montagna.jpg": "The Giostra della Montagna, Pavia's great tournament.",
    "Gran Monastero di Montecroce.jpg": "The Gran Monastero di Montecroce, primatial see of Petran Pavia.",
    "Pavian mountain cuisine.jpg": "A Pavian mountain table: cured meats, hard cheeses, and the stews of the valley winters.",
}


def main():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        config = json.load(f)
    url = config["wiki"]["url"]
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})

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

    ok = True
    for idx, fname in enumerate(FILES, 1):
        path = os.path.join(IMG_DIR, fname)
        if not os.path.exists(path):
            ok = False
            print(f"[{idx}/12] MISSING: {fname}")
            continue
        with open(path, "rb") as f:
            file_data = f.read()
        text = (
            "==Summary==\n" + SUMMARIES[fname] + "\n\n"
            "==Licensing==\n{{CC-BY-SA-3.0}}\n\n"
            "[[Category:Pavia]]\n"
        )
        r = session.post(url, data={
            "action": "upload",
            "filename": fname,
            "comment": f"Upload {fname} for the Pavia article (auto-upload via Takeru)",
            "text": text,
            "token": csrf_token,
            "format": "json",
            "ignorewarnings": "1",
        }, files={"file": (fname, file_data, "image/jpeg")}, timeout=300)
        r.raise_for_status()
        result = r.json()
        if result.get("upload", {}).get("result") == "Success":
            print(f"[{idx}/12] uploaded {fname}")
        else:
            ok = False
            print(f"[{idx}/12] FAILED {fname}: {result}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
