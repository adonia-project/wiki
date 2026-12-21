"""Push articles with namespace prefixes (Module:, Template:) to TALOD wiki."""
import sys, json, requests

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def main():
    if len(sys.argv) < 3:
        print("Usage: python push_namespaced.py <wiki_title> <file.mediawiki> [<wiki_title2> <file2.mediawiki> ...]")
        sys.exit(1)

    config = load_json(CONFIG_PATH)
    api_url = config["wiki"]["url"]
    summary = config["sync"]["edit_summary_push"]

    session = requests.Session()
    session.headers.update({"User-Agent": "Takeru-Sync/2.0 (Letta Code)"})

    # Login
    r = session.get(api_url, params={"action": "query", "meta": "tokens", "type": "login", "format": "json"})
    logintoken = r.json()["query"]["tokens"]["logintoken"]
    r = session.post(api_url, data={
        "action": "login", "lgname": config["wiki"]["bot_username"],
        "lgpassword": config["wiki"]["bot_password"], "lgtoken": logintoken, "format": "json"
    })
    if r.json()["login"]["result"] != "Success":
        print("Login failed")
        sys.exit(1)
    print("Logged in")

    # Get CSRF token
    r = session.get(api_url, params={"action": "query", "meta": "tokens", "format": "json"})
    csrf = r.json()["query"]["tokens"]["csrftoken"]

    # Push each pair
    pairs = [(sys.argv[i], sys.argv[i+1]) for i in range(1, len(sys.argv), 2)]
    for wiki_title, filepath in pairs:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        r = session.post(api_url, data={
            "action": "edit", "title": wiki_title, "text": content,
            "summary": summary, "token": csrf, "format": "json", "bot": "true"
        })
        result = r.json()
        if "error" in result:
            err = result["error"]
            print(f"ERROR: {wiki_title} — {err}")
        else:
            rev_id = result["edit"].get("newrevid", result["edit"].get("oldrevid", "?"))
            print(f"Pushed '{wiki_title}' (rev {rev_id})")

if __name__ == "__main__":
    main()
