import pywikibot
from datetime import datetime

site = pywikibot.Site('en', 'talod')
site.login()

# Get recent changes by the bot account
bot_user = 'C111222333444'
target_date = '2026-05-20'

count = 0
errors = 0

for change in site.recentchanges(user=bot_user, start=datetime(2026, 5, 20, 9, 0), end=datetime(2026, 5, 20, 9, 15), namespaces=None):
    try:
        page = pywikibot.Page(site, change['title'])
        # Get all revisions, find the one before the bot's edit
        revisions = list(page.revisions(total=5))
        if len(revisions) > 1:
            # The bot's edit should be the latest or near-latest
            for i, rev in enumerate(revisions):
                if rev.user == bot_user:
                    # Revert to the revision before the bot's
                    if i + 1 < len(revisions):
                        old_rev = revisions[i + 1]
                        page.edit(old_rev.text, summary='Mass rollback: reverting accidental bot edits from sync_talod.py', bot=False)
                        count += 1
                        print(f"Reverted: {change['title']}")
                    break
    except Exception as e:
        errors += 1
        print(f"ERROR on {change['title']}: {e}")

print(f"\nDone. Reverted: {count}, Errors: {errors}")
