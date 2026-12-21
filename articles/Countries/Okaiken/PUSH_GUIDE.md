# Push Guide: Okaiken PM Articles → TALOD Wiki

## Overview

This guide covers pushing the updated Prime Minister articles from the local filesystem to the TALOD Miraheze wiki at https://talod.miraheze.org

**Total files to push:**
- ~55 PM articles (new + expanded + fixed)
- 4 redirects
- 2 PM list updates (root + Politics/)
- ~69 image placeholders (filenames referenced in articles — actual images need creation/upload separately)

---

## How to Push

### Option A: Manual (Recommended for quality control)
1. Go to https://talod.miraheze.org/wiki/ARTICLE_NAME?action=edit
2. Copy the content from the local .mediawiki file
3. Paste into the wiki editor
4. Save with edit summary like "Expanded article" or "Updated terminology"

### Option B: API (Faster for bulk)
Use the MediaWiki API with bot credentials:
```
POST https://talod.miraheze.org/w/api.php
  action=edit
  title=ARTICLE_NAME
  text=<article content>
  bot=true
  token=<csrf_token>
```

### Option C: Python with mwclient
```python
import mwclient
site = mwclient.Site('talod.miraheze.org', path='/w/')
site.login('USERNAME', 'PASSWORD')
page = site.pages['Article Name']
page.save(text, 'Edit summary')
```

---

## Critical: Filename → Wiki Title Mapping

Our local files use **no macrons** in filenames. The wiki may use **macrons** (ō, ū, ē, ī, ā) in article titles. When pushing, use the CORRECT wiki article title.

### PMs with macron wiki titles (check before pushing)

| Local Filename | Wiki Article Title (check first) |
|---|---|
| Koki Hirota.mediawiki | Kōki Hirota |
| Sho Konoe.mediawiki | Shō Konoe |
| Tadahisa Johei.mediawiki | Tadahisa Jōhei |
| Reijiro Wakatsuki.mediawiki | Reijirō Wakatsuki |
| Reijiro Masuko.mediawiki | Reijirō Masuko |
| Ichiro Hatoyama.mediawiki | Ichirō Hatoyama |
| Takaaki Kato.mediawiki | Takaaki Katō |
| Masazumi Kato.mediawiki | Masazumi Katō |
| Fumio Goto.mediawiki | Fumio Gotō |
| Makoto Saito.mediawiki | Makoto Saitō |
| Kinmochi Saionji.mediawiki | Kinmochi Saionji |
| Kiichiro Hiranuma.mediawiki | Kiichirō Hiranuma |
| Munenori Mitsui.mediawiki | Munenori Mitsui |
| Takanibu Kinoshita.mediawiki | Takanibu Kinoshita |
| Toshiyuki Taguchi.mediawiki | Toshiyuki Taguchi |
| Kanezane Enoki.mediawiki | Kanezane Enoki |
| Mitsunari Taku.mediawiki | Mitsunari Taku |
| Toki Hira.mediawiki | Toki Hira |
| Seinosuke Matsuoka.mediawiki | Seinosuke Matsuoka |
| Ryuichi Koyanagi.mediawiki | Ryūichi Koyanagi |
| Kenzan Mihashi.mediawiki | Kenzan Mihashi |
| Korekiyo Takahashi.mediawiki | Korekiyo Takahashi |
| Masaharu Ashikaga.mediawiki | Masaharu Ashikaga |
| Shishido Hayashi.mediawiki | Shishido Hayashi |
| Matsu Noba.mediawiki | Matsu Noba |
| Kiyokazu Abo.mediawiki | Kiyokazu Abo |
| Juichi Miyazaki.mediawiki | Juichi Miyazaki |
| Masaaki Fukuda.mediawiki | Masaaki Fukuda |
| Takeo Fukuda.mediawiki | Takeo Fukuda |
| Tsutomu Hata.mediawiki | Tsutomu Hata |
| Junichiro Okazaki.mediawiki | Junichirō Okazaki |
| Naoto Emi.mediawiki | Naoto Emi |
| Kentaro Tokuyama.mediawiki | Kentarō Tokuyama |
| Hideaki Fujio.mediawiki | Hideaki Fujio |
| Michio Watanabe.mediawiki | Michio Watanabe |
| Katsuya Okada.mediawiki | Katsuya Okada |

**IMPORTANT:** Before pushing each article, check the wiki to see if the article already exists and what title it uses. Some may use macrons, some may not. When in doubt, check `https://talod.miraheze.org/wiki/Special:Search?search=NAME`

---

## Push Order (Priority)

### Phase 1: New Articles (don't exist on wiki yet)
These are completely new — just create them.

1. **Makoto Saito** — wiki has no article
2. **Fumio Goto** — wiki has only a stub
3. **Takaaki Kato** — wiki has only a stub (at "Katō Takaaki")
4. **Masazumi Kato** — wiki has a full article (at "Katō Masazumi") — OVERWRITE with our version (fixes "Sukoyria" term)

### Phase 2: Expanded Stubs (wiki has stubs — overwrite)
These exist as stubs on the wiki. Push our full versions.

5. Sho Konoe
6. Kanezane Enoki
7. Mitsunari Taku
8. Toki Hira
9. Kinmochi Saionji
10. Seinosuke Matsuoka
11. Ryuichi Koyanagi
12. Reijiro Masuko
13. Kenzan Mihashi
14. Korekiyo Takahashi
15. Takanibu Kinoshita
16. Masaharu Ashikaga
17. Shishido Hayashi
18. Matsu Noba
19. Kiyokazu Abo
20. Kiichiro Hiranuma
21. Munenori Mitsui
22. Fumihiro Takanaka
23. Ichiro Hatoyama
24. Takeo Fukuda
25. Tsutomu Hata
26. Junichiro Okazaki
27. Naoto Emi
28. Kentaro Tokuyama
29. Hideaki Fujio
30. Michio Watanabe
31. Katsuya Okada

### Phase 3: Rewritten Articles (wiki has wrong content)
These have articles on the wiki but with WRONG content.

32. **Katsuya Okada** — wiki article describes wrong person (Progressive 1993-95, should be LDP 1998-2003)
33. **Michio Watanabe** — wiki has wrong kanji, dates, party

### Phase 4: Updated Existing Articles (fix terminology)
These have full articles on the wiki but need terminology fixes.

34. Koki Hirota — "United Midlands" → Etrusca, "Shaydian" → Illypnian
35. Shigehara Honda — same fixes
36. Heitaro Seda — same fixes
37. Tadayama Ishida — same fixes

### Phase 5: New Articles Created This Session
38. Juichi Miyazaki — wiki may have stub
39. Masaaki Fukuda — wiki may have stub
40. Tadahisa Johei — wiki has article, check if needs update

### Phase 6: PM List Updates
41. **List of Prime Ministers of Okaiken** — root version (wikilinks fixed, Ikazaki birth year)
42. **List of Prime Ministers of Okaiken** — Politics/ version (wikilinks fixed)

### Phase 7: Redirects to Create on Wiki
Create these redirect pages on the wiki:

| Redirect Page | Target |
|---|---|
| Enoki Kanezane | Kanezane Enoki |
| Fukuda Takeo | Takeo Fukuda |
| Ashikaga Masaharu | Masaharu Ashikaga |
| Ishimoto Tokuma | Kagetora Ishimoto |
| Prince Tago | Tago Shoka |
| Kato Takaaki | Takaaki Kato |

Also create macron-to-plain redirects if the wiki uses macron titles:
| Katō Takaaki | → Takaaki Kato |
| Katō Masazumi | → Masazumi Kato |
| Gotō Fumio | → Fumio Goto |
| Saitō Makoto | → Makoto Saito |
(etc. — create reverse redirects so both naming conventions work)

---

## Image Files Referenced in Articles

These are the image filenames referenced in articles. They need to be uploaded to the wiki as actual image files. Until uploaded, they'll show as broken red links.

### Portrait images (infobox — 1 per PM)
See the PM list for all portrait filenames. Key ones:
- Juichi Miyazaki.png
- Sho Konoe.png
- Toshiyuki Taguchi.png
- Kanezane Enoki.png
- (etc. — ~55 portrait images total)

### Event images (body — 69 total, added this session)
These are the new placeholder images added throughout article bodies:
- Saito Restoration Proclamation 1872.png
- Saito Constitution Promulgation 1890.png
- Harbin Assassination 1902.png
- Dagit Treaty Renegotiation 1878.png
- First Diet Elections 1890.png
- Mitoyagi-Zong Treaty Signing 1895.png
- Grand Coalition Diet Session 1932.png
- Taisei Yokusankai Formation 1940.png
- July 7 Incident 1940.png
- Volisanian Oil Embargo Impact 1938.png
- Battle of Henshall Atoll 1949.png
- Armistice of Okami Signing 1952.png
- OSDF Formation Ceremony 1956.png
- Adonian Community Accession 1957.png
- Quiet Revolution Protest 1968.png
- Go-go 8090 OSE 225 Chart 1987.png
- Miyazaki Hotel Scandal Press Conference 1990.png
- Fukuda Threshold OSE Crash 1991.png
- Banking Reform Zombie Banks 1999.png
- Jutsu Restoration Constitutional Referendum 2011.png
- (and ~49 more — see individual articles for full list)

**NOTE:** These are PLACEHOLDERS. Carl will generate the actual images later. When uploading, use the EXACT filename referenced in the article.

---

## Pre-Push Checklist

Before pushing each article:
- [ ] Check the wiki for the existing article title (macrons vs no macrons)
- [ ] If the wiki uses macrons, push to the macron title
- [ ] Create a plain-ASCII redirect to the macron title
- [ ] Verify the article renders correctly after pushing
- [ ] Check for any broken wikilinks (red links to articles that don't exist yet)

---

## Known Issues to Watch

1. **Duplicate files on disk** — Some PMs have two files due to encoding issues (e.g., "Fumio Goto.mediawiki" appears twice in directory listings). Always push the LARGER file (the full article, not the stub).

2. **Macron encoding** — The kanji in the articles IS properly encoded (UTF-8). The `??` display in PowerShell is just a console rendering issue. The wiki will display the kanji correctly.

3. **Wiki article moves** — If the wiki has "Katō Masazumi" (Family Given) and we want "Masazumi Kato" (Given Family), we need to either:
   - Move the wiki page (requires admin rights)
   - Create a new page at "Masazumi Kato" and turn the old one into a redirect
   - Carl should decide which approach to use

4. **The `| native_name = ?? ??` fields** — These are NOT broken. The kanji is properly encoded in UTF-8, it just displays as `??` in PowerShell. The wiki will render it correctly.
