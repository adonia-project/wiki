import pywikibot
import os

site = pywikibot.Site('en', 'talod')
site.login()

# ONLY push these two articles - nothing else
articles = {
    'Hirogawa Prefecture': r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Hirogawa Prefecture.mediawiki',
    'Kofu Prefecture': r'B:\02_GIT CONNECTED\wiki\articles\Countries\Okaiken\Kofu Prefecture.mediawiki',
}

for title, filepath in articles.items():
    if not os.path.exists(filepath):
        print(f"ERROR: File not found: {filepath}")
        continue
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    page = pywikibot.Page(site, title)
    page.text = content
    page.save(summary=f'Created {title} article (prefecture of Okaiken)', bot=False, minor=False)
    print(f"Pushed: {title}")

print("Done. Only 2 articles pushed.")
