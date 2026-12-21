# PYRAMID30 -- Complete Handoff Pack for Antigravity
**Prepared by Takeru (archivist agent) on 2026-11-14. Everything needed to continue the weekly PYRAMID30 chart cycle.**

---

## 1. What PYRAMID30 is

PYRAMID30 is the in-universe Billboard-style chart franchise of the TALOD wiki (talod.miraheze.org), covering three fictional countries on the Adonia worldbuilding project:

| Country | Article title | Chart name (in-universe) |
|---|---|---|
| **Okaiken** (岡井県, Sanese archipelago nation) | List of PYRAMID30 Okaiken number-one singles of 2026 | Billboard Okaiken Hot 100 |
| **Yanbaru** (island nation, Okinawan-analogue) | List of PYRAMID30 Yanbaru number-one singles of 2026 | compiled by Yanbaru Pyramid Records |
| **Dagit** (Volisanian/Hispanic Filipino-analogue) | List of PYRAMID30 Dagit number-one singles of 2026 | Billboard Dagit Hot 100 + Top Dagiti Songs (domestic) |

Each week, REAL-WORLD data is fetched from Billboard Japan Hot 100 and Billboard Philippines Hot 100, filtered through in-universe editorial rules, then written into these articles as if the fictional countries had their own charts. Real artists/songs are kept; venues, geography, companies, and institutions are renamed in-universe.

**Live revision IDs as of last push (2026-10-25 cycle):** Okaiken 34735, Yanbaru 34736, Dagit 34737.

---

## 2. Local files (authoritative working copies)

Located in B:\02_GIT CONNECTED\wiki\articles\ :

- pyramid30_okaiken_2026.mediawiki
- pyramid30_yanbaru_2026.mediawiki
- pyramid30_dagit_2026.mediawiki

**CRITICAL: These files use LF line endings. Patch anchors MUST use \n, never \r\n.** (A whole patch batch once failed because of this.)

Each file structure:
1. Intro prose ending with an **"As of {Sunday date}, 2026, ..."** line -- update this date every cycle.
2. Chart-description paragraphs (methodology -- do not touch).
3. **Weekly narrative paragraphs** -- chronological prose, one paragraph per week, flowing directly into:
4. `==Weekly Chart history==` -- the table. Format: `!scope="row"|{Month day}` then `|Title`, `|Artist`, `|Producer`, `|Label`, `|Album/notes`. New rows go before the closing `|}`. When a song holds for multiple weeks, ALL content cells get `rowspan="N"` on the block's first row and subsequent weeks are bare `|-\n!scope="row"|{date}` rows.
5. `==Monthly Chart history==` -- monthly #1 tables, updated at month end.

---

## 3. Weekly workflow (the Sunday cycle)

1. **Trigger**: Sunday. The user typically says something like "it's sunday, that means time for another Pyramid30!"
2. **Fetch real charts** (web search):
   - Billboard Japan Hot 100 -- published **Wednesday**; the Wednesday issue maps to the **following Sunday's** PYRAMID30 issue. Sources: billboard-japan.com chart pages + /d_news/detail/ news articles (the news articles give the sales/streaming breakdowns -- very useful).
   - Billboard Philippines Hot 100 + Top Philippine Songs -- dated **Saturday**; same Sunday mapping. Source: billboardphilippines.com.
3. **Filter** through the editorial rules (section 4).
4. **Decide picks** for each country (section 5).
5. **Patch** the three local files: update "As of" date, insert one narrative paragraph before `==Weekly Chart history==` (anchor on the last sentence of the prior paragraph + "\n\n==Weekly Chart history=="), insert the table row(s).
6. **Verify** (anchor counts must equal 1; count the new date rows + narrative mentions).
7. **Push all three** to TALOD via the API (section 8).
8. **Log** the cycle.

**Date mapping example**: Billboard Japan published Wed 2026-10-21 (tracking Oct 12-18) + Billboard PH dated Sat 2026-10-24 -> PYRAMID30 issue "Week of October 25, 2026".

---

## 4. Editorial filter rules (THE CORE)

Backstory: in-universe, the Youth Entertainment Regulation Act (YERA, 2005) dismantled the idol factory model for minors, and the Idol Liberation Act (ILA, 2010) dismantled agency monopolies. The PYRAMID30 charts are the "post-idol" era charts. This drives who may top them.

### BANNED -- exclude SILENTLY (never chart them at #1; do not even mention them in weekly entries):
- **STARTO / Johnny's male idol groups** (and STARTO-affiliated solo projects -- e.g. KAITO, the solo moniker of King & Prince's Kaito Takahashi, was excluded)
- **Stardust / EBiDAN bishonen groups** (M!LK, EBiDAN collaboration singles like "Yes! Tokyo", etc.)
- **K-pop male idol groups** and **C-pop male idol groups**
- **LAPONE / Produce-style survival-show groups** (JO1, INI, OWV, KO1KEYZ -- KO1KEYZ, the 12-member Produce 101 Japan SHINSEKAI group, was real-chart #1 with 525K CDs in Oct 2026 and was silently passed over)

### ALLOWED:
- **Female idol groups**: Sakamichi/46-series (Nogizaka46, Sakurazaka46, Hinatazaka46), AKB48 family (AKB48, SKE48, STU48), =LOVE, !=ME, approx-JOY (Sashihara Rino-produced), Cutie Street, FRUITS ZIPPER, etc.
- **EXILE TRIBE / dance-vocal crews** (THE JET BOY BANGERZ)
- **BMSG / BE:FIRST** and other non-monopoly independents
- **Number_i / TOBE** (Hirao/Kishi left STARTO for TOBE -- eligible)
- **Artist-centric musicians** (Kenshi Yonezu, King Gnu, Vaundy, Sakanaction, Mrs. GREEN APPLE, aiko, back number, YOASOBI, etc.)
- **Domestic hip-hop / R&B** (Awich, LANA, JP THE WAVY, Yuki Chiba, Ayumu Imazu...)
- Female K-pop groups are not banned (they just rarely matter for the pick)

### STYLE RULE (user directive, PERMANENT):
**"For the chart history, do not mention exclusion reasons."** Weekly/monthly entries NEVER say who was excluded or why. The author applies exclusions at their own discretion; published entries only report who topped the chart and why they are notable. The only place exclusion language may appear is the paragraph describing the chart's *policy itself* (e.g. the January 2026 revised guidelines), never individual entries.

So when the real #1 is banned, the PYRAMID30 #1 is simply the highest-ranked eligible track, reported straight -- no mention of the passed-over song in the entry. (Internal logs may note silent exclusions; the wiki entries may not.)

---

## 5. How to pick each country's #1

### Okaiken
Direct transpose of the Billboard Japan Hot 100 after filtering: the highest-ranked eligible track is the PYRAMID30 Okaiken #1. (When the real #1 is eligible -- like Sakurazaka46 in Oct 2026 -- it is a straight #1.)

### Yanbaru
NOT a direct transpose. Yanbaru is an Okinawan-analogue island nation with a domestic-focused chart. Priorities:
1. **Domestic Yanbarun artists** (Anly, HY, MITCHAI, RUMBLE, Cocco, ORANGE RANGE, OZworld, Irei Shunichi, RYUKYUDISKO, Akane Murayoshi, HARIKUYAMAKU...) when they have a notable week.
2. Otherwise the strongest **Okaiken crossover** -- usually by streaming strength (e.g. Ayumu Imazu "Musubi" took the summit on 9.30M streams over MGA "Brand New"'s 5.48M in late Oct 2026).
3. The "Island R&B" scene is a recurring narrative thread.
Judgment call -- the pick should tell a good chart story.

### Dagit
Based on Billboard Philippines. Two rankings exist in-universe: overall **Billboard Dagit Hot 100** (foreign acts can top it -- ADELA had a 6-week reign) and **Top Dagiti Songs** (domestic-only). PYRAMID30 Dagit #1s are domestic acts: Mariah Deborah, fitterkarma, Cup of Joe, Hev Abi, Arthur Nery, Denise Julia, Flow G, Skusta Clee, RAPROJECT SIX & MADAM SAUSE, Jolianne, Jin DC, Esremborak, BLAZiNBONE, Louie Grammz...

---

## 6. Formatting conventions (per-country table cells)

### Okaiken table row format:
```
!scope="row"|October 25
|Ai MUST BE<br><small>"愛MUST BE"</small>
|[[w:Sakurazaka46|Sakurazaka46]]
|Yasushi Akimoto
|Sony Music Okaiken
|''16th single''
```
- Japanese titles: romanized title, then `<br><small>"kanji"</small>` on the same line.
- Artist links are real-world interwiki: `[[w:Artist|Artist]]`. Real artist names ARE kept (the in-universe sweep renames geography/companies, not artists).
- Label conventions: **Sony Music Okaiken** (46/48 groups), Universal Music Okaiken (AKB48), EMI Records / Universal Music Okaiken (Mrs. GREEN APPLE), Okaiken Arts (Number_i domestic releases), BMSG / Okaiken Arts (BE:FIRST), Okaiken Def Jam (hip-hop), SME Records / Sony Music Okaiken (Yonezu). Independent acts: "Independent" or "YAO (independent)".
- Producers: 46/48 groups = **Yasushi Akimoto**; Sashihara groups (=LOVE, !=ME, approx-JOY) = **Sashihara Rino**; MGA = Motoki Ohmori.
- Album/notes column: single ordinals (''18th single'', ''68th single''), album names (''POPS''), or notes (''Spider-Man: Brand New Day theme song'', ''Released as a digital single'').

### Yanbaru rows: same 6-column shape; domestic labels (Asahi Records for HY, Sony Music, Victor Entertainment, "Independent").

### Dagit rows: 6 columns, mostly "Independent" label + ''Single''; use rowspan="N" for multi-week reigns (extend ALL five content cells).

### Narrative paragraph (inserted before `==Weekly Chart history==`):
- One paragraph per week, starting "The week of {Month day} saw ..."
- Report: who hit #1, sales/streaming numbers, chart movements (old #1's fate), notable debuts/climbs as color, records/milestones.
- NO exclusion mentions. NO bullet points. Wikitext conventions: bold with triple apostrophes, links [[w:...]], italics with double apostrophes.

### In-universe renames (leak sweep -- NEVER use the real names in article text):
| Real | In-universe |
|---|---|
| Billboard Japan (Hot 100) | Billboard Okaiken (Hot 100) |
| Billboard Philippines / Top Philippine Songs | Billboard Dagit / Top Dagiti Songs |
| Oricon | Nikkan |
| Japan (geographic/institutional refs) | Okaiken |
| Okinawa / Ryukyuan / Uchinaaguchi / Okinawan | Yanbaru / Yanbarun |
| Philippines / Filipino / OPM / P-pop | Dagit / Dagiti / ODM (Original Dagiti Music) / D-pop |
| Naha | Yomitan |
| Urasoe | Gusukuyama |
| Kume Island | Irikashima |
| Ie Island | Agarishima |
| Nagoya | Toyozawa |
| Tokyo | Okami |
| World War II | Great Adonian War (GAW) |
| ROCK IN JAPAN FES | ROCK IN OKAIKEN FESTIVAL |
| TikTok | short-video / "a short-video meme" |
| Real PH cities (Iloilo, Cebu, Quezon City...) | Akyatan, Dakbayan, etc. |
Real artist names, song titles, album titles, and film titles (Spider-Man: Brand New Day, ALL OUR TOMORROWS) are KEPT.

---

## 7. Complete 2026 weekly #1 history (state as of the Oct 25, 2026 issue)

### Okaiken (weekly #1 runs, oldest first):
- Jan 4-11: Kenshi Yonezu "Iris Out"
- Jan 18-25: Mrs. GREEN APPLE "lulu."
- Feb 1-15: Awich "EMPRESS"
- Feb 22: Number_i "GOAT -Remix-" (feat. Megan Thee Stallion)
- Mar 1: AKB48 "Nagorizakura" -- Mar 8: milet "The Story of Us" -- Mar 15: BANGERS "SHOWTIME" -- Mar 22: THE JET BOY BANGERZ "HEAD UP" -- Mar 29: LANA "PAPER TRAIL"
- Apr 5: Ralph & Watson "NEON GRAVEYARD" -- Apr 12: King Gnu "GHOST PROTOCOL" -- Apr 19: Creepy Nuts "RUN IT UP (Remix)"
- Apr 26-May 10: HANA "Blue Jeans"
- May 17: BE:FIRST "ALL DAY" -- May 24: Sakanaction "夜の踊り子" (viral resurgence) -- May 31: Hinatazaka46 "Kind of Love"
- Jun 7: Cutie Street "Cute na Kyutai / Nice da ne" -- Jun 14: JP THE WAVY "Rodeo" -- Jun 21: B'z "Ultra Soul" (World Cup viral; special editorial exemption) -- Jun 28: Kenshi Yonezu "Karasu"
- Jul 5: !=ME "Ai Kudasai Mase" -- Jul 12-19: BE:FIRST "Missing" -- Jul 26: Number_i "BUGS LIFE"
- Aug 2: Nogizaka46 "Zehi ni Oyobazu" -- Aug 9: MGA "Brand New" -- Aug 16: approx-JOY "Summer Twintail" -- Aug 23: MGA "Brand New" (reclaim) -- Aug 30: AKB48 "Suki-ish"
- Sep 6: =LOVE "Koi, Hajimemashita." -- Sep 13: Motoki Ohmori "Hai-iro" (solo debut) -- Sep 20: SKE48 "Tameiki Mirai" -- Sep 27: YAO "Arifureta Sekai no Hate ni"
- Oct 4: Number_i "REBON" -- Oct 11: Hinatazaka46 "Icha Icha Mushi" -- Oct 18: MGA "Kyohan" (共犯) -- Oct 25: Sakurazaka46 "Ai MUST BE" (愛MUST BE)

### Yanbaru (weekly #1 runs, oldest first):
- Jan 4: Anly "Ninufabushi" -- Jan 11-Feb 1: MITCHAI "Shuri no Machi" -- Feb 8: Anly "California"
- Feb 15-Mar 1: Awich "EMPRESS" -- Mar 8-29: HARIKUYAMAKU "AMBIENTAL" -- Apr 5-26: RUMBLE "origin"
- May 3-10: HY "with you" -- May 17-24: Irei Shunichi "Ryukyu HERO" -- May 31: RYUKYUDISKO "AcchaBee Neo"
- Jun 7: HY "Cha Cha Cha Chanpuru" -- Jun 14: ORANGE RANGE "1000%" -- Jun 21: B'z "Ultra Soul" -- Jun 28: Kenshi Yonezu "Karasu"
- Jul 5: HY "blue heart" -- Jul 12-19: OZworld "Those Days" -- Jul 26: ORANGE RANGE "CURRY食べたい"
- Aug 2: Akane Murayoshi "Akane Bushi" -- Aug 9: MGA "Brand New" -- Aug 16-Sep 6: Cocco "Tsuyoku Hakanai Mono-tachi from okinawa"
- Sep 13: HY "Kokomi" -- Sep 20-Oct 4: YAO "Arifureta Sekai no Hate ni"
- Oct 11-18: MGA "Brand New" (reclaim) -- Oct 25: Ayumu Imazu "Musubi" (結び)

### Dagit (weekly #1 runs, oldest first):
- Jan 5-Feb 23: fitterkarma "Pag-Ibig ay Kanibalismo II" (8 wks)
- (Mar-May: see file tables -- includes Cup of Joe "Multo", fitterkarma, Skusta Clee "Since Day One", Hev Abi "WALANG HIYA", Arthur Nery "Desperado")
- Jun 7: fitterkarma "Kalapastangan" -- Jun 28: Flow G "Driftstar" -- Jul 5: fitterkarma "Kalapastangan" -- Jul 19: Denise Julia "Changes" -- Jul 26-Sep 13: fitterkarma "Kalapastangan" (8 wks)
- Sep 20: Cup of Joe "Multo" -- Sep 27: fitterkarma "Kalapastangan"
- Oct 4-25: Mariah Deborah "Na Para Bang" (4 wks and counting)

**Note**: The weekly tables in the files are the AUTHORITY if this summary conflicts. Multi-week runs = rowspan blocks.

### Recent continuity facts (late Oct 2026, for narrative flow):
- Mrs. GREEN APPLE's album POPS flooded the Okaiken Hot 100 -- all 16 tracks charted for 3 straight weeks (20 simultaneous MGA songs at peak). "Kyohan" was their 3rd Okaiken #1 of 2026; MGA held BOTH PYRAMID30 summits (Okaiken "Kyohan" + Yanbaru "Brand New") with two different singles in the Oct 18 issue -- a first.
- Sakurazaka46 "Ai MUST BE": 16th single, 736,759 first-week CDs (year's largest female-act opening), vaulted 36 to #1; 5th different 46/48-family act to top Okaiken in 2026 (after AKB48, Nogizaka46, SKE48, Hinatazaka46).
- Ayumu Imazu "Musubi": red-string-of-fate love song, digital release Oct 2, #1 streaming two straight weeks (9.30M plays) -- first Yanbaru #1 for Imazu, biggest Island R&B moment of the year.
- Dagit: Mariah Deborah "Na Para Bang" reign at 4 weeks; "Baby 123" (RAPROJECT SIX & MADAM SAUSE) climbed 63 to 3 to #2 -- the summit challenger.
- KO1KEYZ (banned Produce-group) collapsed to #31 in its second week after a 525K debut -- the classic Produce-style cliff (never mention in entries).

---

## 8. Push procedure (TALOD API)

Config: B:\02_GIT CONNECTED\wiki\sync_config.json -- keys wiki.url, wiki.bot_username, wiki.bot_password (bot: **Takeru-Sync**). Article titles are the "List of PYRAMID30 ..." names in section 1. Edit summary format: "Week of {Month day}, {year} chart update".

Working Python pattern (PowerShell: write script files via @'...'@ | Set-Content -Encoding UTF8, never inline python -c):

```python
import json, requests, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')  # REQUIRED on Windows console
c = json.load(open(r'B:\02_GIT CONNECTED\wiki\sync_config.json'))
w = c['wiki']
s = requests.Session()
s.headers.update({'User-Agent': 'Takeru-Sync/1.0'})
r = s.get(w['url'], params={'action':'query','meta':'tokens','type':'login','format':'json'}, timeout=60).json()
token = r['query']['tokens']['logintoken']
r = s.post(w['url'], data={'action':'login','lgname':w['bot_username'],'lgpassword':w['bot_password'],'lgtoken':token,'format':'json'}, timeout=60).json()
assert r.get('login',{}).get('result') == 'Success'   # ALWAYS assert - never edit anonymously
r = s.get(w['url'], params={'action':'query','meta':'tokens','format':'json'}, timeout=60).json()
csrft = r['query']['tokens']['csrftoken']
for fname, title in PAIRS:
    text = io.open(fname, encoding='utf-8').read()
    r = s.post(w['url'], data={'action':'edit','title':title,'text':text,'summary':'Week of ... chart update','token':csrft,'format':'json'}, timeout=120).json()
    print(title, '->', r.get('edit',{}).get('newrevid'))
```

Push ALL THREE pages every cycle (user gets frustrated if one is missed).

### GOTCHAS (hard-won):
1. LF line endings in the .mediawiki files -- patch anchors use \n only.
2. UTF-8 console wrapper on Windows (io.TextIOWrapper) or UnicodeEncodeError on CP1252.
3. Assert login success before any edit (MediaWiki issues anonymous CSRF tokens; failed-login edits once went through anonymously -- disaster).
4. Never mention exclusions in entries (section 4 style rule).
5. Rowspan bookkeeping: when extending a reign, bump rowspan="N" on ALL content cells of the block, add only the bare date row.
6. Update the "As of ..." date line every cycle.
7. Do NOT rewrite live articles with shorter content -- surgical patches to the local files, then full-file push.
8. sync_config.json key names are bot_username/bot_password (not username).
9. Monthly Chart history section is updated at month end (monthly #1 picks) -- separate mini-task.
10. Writing Python source via PowerShell here-strings: NEVER let the payload contain a triple-quote sequence (it terminates the string early and corrupts everything downstream). Also avoid non-ASCII bullets in source; kanji inside strings is fine.

---

## 9. Next steps (first Antigravity cycle)

**Resume point (verified 2026-11-14): the last completed issue is the Week of October 25, 2026.** The Nov 1 and Nov 8 cycles were SKIPPED (no November rows exist in any of the three files; all "As of" lines say October 25). Options for the first Antigravity cycle on Sunday Nov 15: (a) simply continue with the Week of November 15 issue (charts: Billboard Japan published Wed Nov 11, tracking Nov 2-8... actually that issue maps to the Nov 15 issue -- use the latest Wednesday Japan chart and Saturday PH chart available before the Sunday), or (b) backfill Nov 1 / Nov 8 from archived Billboard data first if the user wants an unbroken weekly table. ASK THE USER which they prefer. Either way, the files are always the source of truth -- re-verify their state before patching.

Watch items from the Oct 25 issue:
- Okaiken: does Sakurazaka46 "Ai MUST BE" hold (idol singles usually 1 week) or does Ayumu Imazu "Musubi" finally transpose to the Okaiken summit?
- Dagit: "Baby 123" at #2 -- summit challenger vs Mariah Deborah's 5th week.
- POPS album flood should start receding.

Good luck -- and keep the exclusions silent.
