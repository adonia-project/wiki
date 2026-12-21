import pywikibot
import os

site = pywikibot.Site('en', 'talod')
site.login()

# Push Okami Direwolves article
articles = {
    'Okami Direwolves': r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Culture\Okami Direwolves.mediawiki',
}

for title, filepath in articles.items():
    if not os.path.exists(filepath):
        print(f"ERROR: File not found: {filepath}")
        continue
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    page = pywikibot.Page(site, title)
    page.text = content
    page.save(summary=f'Created Okami Direwolves article (X-League team)', bot=False, minor=False)
    print(f"Pushed: {title}")

print("Done.")
