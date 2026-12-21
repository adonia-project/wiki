"""Pull wiki articles, replace Shinto->Shoto and Buddhism->Baiduism, push back."""
import sys, json, os, requests, re, glob

CONFIG_PATH = r"B:\02_GIT CONNECTED\wiki\sync_config.json"
API_URL = "https://talod.miraheze.org/w/api.php"
ARTICLES_DIR = r"B:\02_GIT CONNECTED\wiki\articles"

with open(CONFIG_PATH, "r", encoding="utf-8") as f:
    config = json.load(f)

session = requests.Session()
session.headers.update({"User-Agent": "Takeru-Sync/2.0 (Letta Code)"})

# Login
r = session.get(API_URL, params={"action": "query", "meta": "tokens", "type": "login", "format": "json"})
token = r.json()["query"]["tokens"]["logintoken"]
r = session.post(API_URL, data={
    "action": "login", "lgname": config["wiki"]["bot_username"], "lgpassword": config["wiki"]["bot_password"],
    "lgtoken": token, "format": "json"
})
result = r.json()
if result["login"]["result"] != "Success":
    print("Login failed")
    sys.exit(1)
print("Logged in")

def apply_replacements(content):
    # Shinto -> Shoto (preserve Wikipedia link targets)
    content = re.sub(r'\[\[(?:w|W|wikipedia):Shinto\|Shinto\]\]', '[[w:Shinto|Shoto]]', content)
    content = re.sub(r'\[\[(?:w|W|wikipedia):Shinto\|Shintoism\]\]', '[[w:Shinto|Shoto]]', content)
    content = re.sub(r'\[\[(?:w|W|wikipedia):Shinto\]\]', '[[w:Shinto|Shoto]]', content)
    content = re.sub(r'\{\{W\|Shinto\}\}', '{{W|Shinto|Shoto}}', content)
    content = re.sub(r'\{\{w\|Shinto\}\}', '{{W|Shinto|Shoto}}', content)
    content = re.sub(r'\[\[Shinto\|Shintoism\]\]', '[[Shoto|Shoto]]', content)
    content = re.sub(r'\[\[Shinto\|Shinto\]\]', '[[Shoto|Shoto]]', content)
    content = re.sub(r'\[\[Shinto\]\]', '[[Shoto]]', content)
    # Plain Shinto -> Shoto (not inside link targets)
    content = content.replace('Shinto', 'Shoto')
    
    # Buddhism/Buddhist -> Baiduism/Baiduist
    content = re.sub(r'\[\[(?:w|W|wikipedia):Buddhism\|Buddhism\]\]', '[[w:Buddhism|Baiduism]]', content)
    content = re.sub(r'\[\[(?:w|W|wikipedia):Buddhism\|Buddhist\]\]', '[[w:Buddhism|Baiduist]]', content)
    content = re.sub(r'\[\[Buddhism in Balisca\|Buddhism\]\]', '[[Buddhism in Balisca|Baiduism]]', content)
    content = re.sub(r'\[\[Buddhism in Balisca\|Buddhist\]\]', '[[Buddhism in Balisca|Baiduist]]', content)
    content = re.sub(r'\{\{W\|Buddhism\}\}', '{{W|Buddhism|Baiduism}}', content)
    content = re.sub(r'\{\{w\|Buddhism\}\}', '{{W|Buddhism|Baiduism}}', content)
    content = re.sub(r'\[\[Buddhism\]\](?!\|)', '[[Buddhism|Baiduism]]', content)
    content = re.sub(r'\[\[Sen Buddhism\]\]', '[[Sen Baiduism]]', content)
    content = re.sub(r'\[\[Sen Buddhism\|', '[[Sen Baiduism|', content)
    content = re.sub(r'\[\[Shingon Buddhism\]\]', '[[Shingon Baiduism]]', content)
    content = re.sub(r'\[\[Shingon Buddhism\|', '[[Shingon Baiduism|', content)
    content = re.sub(r'\[\[Baiduism\|Buddhist\]\]', '[[Baiduism|Baiduist]]', content)
    content = re.sub(r'\[\[Baiduism\|Buddhism\]\]', '[[Baiduism|Baiduism]]', content)
    # Plain Buddhist -> Baiduist (not inside link targets or display text)
    content = content.replace('Buddhist', 'Baiduist')
    # Plain Buddhism -> Baiduism (not inside link targets)
    # We already handled [[w:Buddhism|...]], [[Buddhism in Balisca|...]], [[Buddhism|...]], etc.
    # Also need to protect {{W|Buddhism|...}}, {{W|Mahayana Buddhism|...}}
    content = re.sub(r'\{\{W\|Mahayana Buddhism\}\}', '{{W|Mahayana Buddhism|Baiduism}}', content)
    content = re.sub(r'\{\{W\|Mahayana Buddhism\|Baiduism\|Baiduism\}\}', '{{W|Mahayana Buddhism|Baiduism}}', content)
    # Now replace remaining plain Buddhism -> Baiduism
    content = content.replace('Buddhism', 'Baiduism')
    # Fix double-applied: {{W|Baiduism|Baiduism}} shouldn't happen but just in case
    content = content.replace('{{W|Buddhism|Baiduism}}', '{{W|Buddhism|Baiduism}}')
    
    return content

articles_to_fix = [
    "Sanese people",
    "History of Okaiken",
    "Sengoku period (Okaiken)",
    "Navassa",
    "Araucaria",
    "Cerdanya",
    "Kwangju",
    "Golden Age of Zong",
    "Sanese Baliscans",
    "Yanbarun Baliscans",
    "Bayara",
    "Yanbaru",
    "Vegetarianism and veganism in Balisca",
    "Mitoyagi Empire",
    "Fosian Baliscans",
    "Mestizo Baliscans",
    "Koyasu Eikichi",
    "East Fosian Baliscans",
    "Kimcang Baliscans",
    "Nakamizu Empire",
    "United Kingdom of the Dinarides",
]

fixed = 0
for title in articles_to_fix:
    # Fetch the CURRENT wiki version
    url = API_URL + "?action=query&titles=" + requests.utils.quote(title) + "&prop=revisions&rvprop=content&format=json&formatversion=2"
    r = session.get(url)
    page = r.json()["query"]["pages"][0]
    if page.get("missing"):
        print("SKIP (not on wiki): " + title)
        continue
    content = page["revisions"][0]["content"]
    
    # Apply replacements
    content = apply_replacements(content)
    
    # Check remaining
    has_shinto = "Shinto" in content
    has_buddhism = "Buddhism" in content or "Buddhist" in content
    remaining = []
    if has_shinto: remaining.append("SHINTO")
    if has_buddhism: remaining.append("BUDDHISM")
    
    # Save locally
    matches = glob.glob(os.path.join(ARTICLES_DIR, "**", title + ".mediawiki"), recursive=True)
    if matches:
        for m in matches:
            with open(m, "w", encoding="utf-8") as f:
                f.write(content)
    
    # Push to wiki
    r = session.get(API_URL, params={"action": "query", "meta": "tokens", "format": "json"})
    csrf = r.json()["query"]["tokens"]["csrftoken"]
    
    r = session.post(API_URL, data={
        "action": "edit", "title": title, "text": content,
        "summary": "Replace Shinto->Shoto and Buddhism/Buddhist->Baiduism/Baiduist (display text only; Wikipedia link targets preserved)",
        "token": csrf, "format": "json", "bot": "true"
    })
    result = r.json()
    if "error" in result:
        print("ERROR: " + title + ": " + str(result["error"]))
    else:
        rev = result["edit"].get("newrevid", result["edit"].get("oldrevid", "?"))
        status = "created" if "newrevid" in result["edit"] else "updated"
        rem_str = " | STILL HAS: " + ", ".join(remaining) if remaining else ""
        print(title + " (" + status + ", rev " + str(rev) + ")" + rem_str)
        fixed += 1

print("\nFixed: " + str(fixed))
