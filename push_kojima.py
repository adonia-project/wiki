"""Push the Kojima clan article to TALOD Miraheze wiki."""
import sys, json, requests, os

sys.stdout.reconfigure(encoding='utf-8')

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
API_URL = "https://talod.miraheze.org/w/api.php"
ARTICLE_PATH = r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Kojima clan.mediawiki"
TITLE = "Kojima clan"
SUMMARY = "New article: Kojima clan — diplomatic truce with Shigetada secured northern flank before Tone"

def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def login(session, username, password):
    r = session.get(API_URL, params={"action": "query", "meta": "tokens", "type": "login", "format": "json"})
    token = r.json()["query"]["tokens"]["logintoken"]
    r = session.post(API_URL, data={
        "action": "login", "lgname": username, "lgpassword": password,
        "lgtoken": token, "format": "json"
    })
    result = r.json()
    if result["login"]["result"] != "Success":
        print(f"Login failed: {result['login']}")
        sys.exit(1)
    print(f"Logged in as {username}")

def get_csrf(session):
    r = session.get(API_URL, params={"action": "query", "meta": "tokens", "format": "json"})
    return r.json()["query"]["tokens"]["csrftoken"]

def main():
    config = load_config()
    session = requests.Session()
    session.headers.update({"User-Agent": "Takeru-Sync/2.0 (Letta Code)"})
    login(session, config["wiki"]["bot_username"], config["wiki"]["bot_password"])

    with open(ARTICLE_PATH, "r", encoding="utf-8") as f:
        content = f.read()
    print(f"Article size: {len(content)} chars")

    # Check if page exists
    r = session.get(API_URL, params={"action": "query", "titles": TITLE, "format": "json"})
    pages = r.json()["query"]["pages"]
    page_id = list(pages.keys())[0]
    is_new = (page_id == "-1")
    print(f"Page exists: {not is_new}")

    csrf = get_csrf(session)
    r = session.post(API_URL, data={
        "action": "edit", "title": TITLE, "text": content,
        "summary": SUMMARY, "token": csrf, "format": "json", "bot": "true"
    })
    result = r.json()
    if "error" in result:
        print(f"ERROR: {result['error']}")
        sys.exit(1)
    rev = result["edit"].get("newrevid", result["edit"].get("oldrevid", "?"))
    status = "created" if "newrevid" in result["edit"] else "updated"
    print(f"Pushed '{TITLE}' ({status}, rev {rev})")

if __name__ == "__main__":
    main()
