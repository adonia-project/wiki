"""Push all Sengoku period articles to TALOD Miraheze wiki."""
import sys, json, hashlib, requests, os

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
API_URL = "https://talod.miraheze.org/w/api.php"
ARTICLES_DIR = r"B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken"

FILES = [
    "Warrior culture in Sengoku Okaiken.mediawiki",
    "Hostage system in Sengoku Okaiken.mediawiki",
    "Naval warfare in Sengoku Okaiken.mediawiki",
    "Women in Sengoku Okaiken.mediawiki",
    "Castles in Sengoku Okaiken.mediawiki",
    "Sengoku period (Okaiken).mediawiki",
    "Education in Sengoku Okaiken.mediawiki",
    "Religion in Sengoku Okaiken.mediawiki",
]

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

def push(session, title, content, csrf, is_new):
    summary = "Created via Takeru (Letta Code auto-sync)" if is_new else "Updated via Takeru (Letta Code auto-sync)"
    r = session.post(API_URL, data={
        "action": "edit", "title": title, "text": content,
        "summary": summary, "token": csrf, "format": "json", "bot": "true"
    })
    result = r.json()
    if "error" in result:
        print(f"ERROR pushing '{title}': {result['error']}")
    else:
        rev = result["edit"].get("newrevid", result["edit"].get("oldrevid", "?"))
        status = "created" if "newrevid" in result["edit"] else "updated"
        print(f"Pushed '{title}' ({status}, rev {rev})")

def main():
    config = load_config()
    session = requests.Session()
    session.headers.update({"User-Agent": "Takeru-Sync/2.0 (Letta Code)"})
    login(session, config["wiki"]["bot_username"], config["wiki"]["bot_password"])

    csrf = None
    pushed = 0
    for filename in FILES:
        filepath = os.path.join(ARTICLES_DIR, filename)
        if not os.path.exists(filepath):
            print(f"SKIP: '{filename}' not found")
            continue
        title = filename.replace(".mediawiki", "")
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        # Check if page exists
        r = session.get(API_URL, params={"action": "query", "titles": title, "format": "json"})
        pages = r.json()["query"]["pages"]
        page_id = list(pages.keys())[0]
        is_new = (page_id == "-1")
        # Get fresh CSRF for each edit (Miraheze can expire tokens)
        csrf = get_csrf(session)
        push(session, title, content, csrf, is_new)
        pushed += 1

    print(f"\nDone. Pushed {pushed} page(s).")

if __name__ == "__main__":
    main()
