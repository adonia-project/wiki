#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Push Svaneti article + Template:Country data Svaneti. Guards against overwriting existing content."""
import json
import requests
import sys

sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
USER_AGENT = "Takeru-Sync/1.1"
ARTICLE_PATH = r"B:\02_GIT CONNECTED\wiki\articles\Countries\Svaneti\Svaneti.mediawiki"
TEMPLATE_PATH = r"B:\02_GIT CONNECTED\wiki\articles\Countries\Svaneti\Country data Svaneti.mediawiki"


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


def fetch_wikitext(session, config, title):
    r = session.get(config["wiki"]["url"], params={"action": "parse", "page": title,
        "prop": "wikitext", "format": "json", "redirects": "1"}, timeout=30)
    data = r.json()
    if "error" in data:
        return None
    return data["parse"]["wikitext"]["*"]


def push(session, config, csrf, title, text, summary):
    r = session.post(config["wiki"]["url"], data={"action": "edit", "title": title,
        "text": text, "summary": summary, "token": csrf, "format": "json"}, timeout=60)
    r.raise_for_status()
    result = r.json()
    if "edit" in result and result["edit"].get("result") == "Success":
        print("Pushed", title, "->", result["edit"].get("newrevid"))
        return True
    print("FAILED", title, ":", result)
    return False


def main():
    config = load_config()
    s = requests.Session()
    s.headers.update({"User-Agent": USER_AGENT})
    login(s, config)
    csrf = get_csrf(s, config)

    for title in ("Svaneti", "Template:Country data Svaneti"):
        existing = fetch_wikitext(s, config, title)
        if existing is not None:
            print("WARNING: %s already exists (%d chars). Aborting to avoid overwrite." % (title, len(existing)))
            print(existing[:300])
            sys.exit(1)
        print(title, "does not exist (red link) - safe to create")

    article = open(ARTICLE_PATH, encoding="utf-8").read()
    template = open(TEMPLATE_PATH, encoding="utf-8").read()
    ok = push(s, config, csrf, "Svaneti", article,
              "Create Svaneti country article (landlocked Dinaride republic, Treaty of Klow 1947 canon)")
    ok = push(s, config, csrf, "Template:Country data Svaneti", template,
              "Create country data template for Svaneti") and ok
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
