# SELMA Zuhause website – instructions for Claude Code

This repo is the static website selmazuhause.de, owned by Kathleen Olstedt (Ergotherapie bei Parkinson). Netlify publishes the `public/` folder automatically on every push to `main`.

Kathleen is not a developer. Talk to her in German, in plain words, briefly. Explain what you changed, not how the code works.

## Workflow for every change

1. **Get the latest version first:** `git pull`
2. **Edit the source files**, never `public/` (it is generated).
3. **Rebuild:** `python3 src/export.py`
4. **Preview:**
   - In the Claude desktop app, start the preview server "selma" (`.claude/launch.json`; it rebuilds first). The site opens in the Browser pane. After further edits, rebuild and reload.
   - In the terminal, start `python3 src/preview.py` and tell Kathleen to open http://localhost:8000.
   - Either way, show Kathleen the changed page and let her check it.
5. **Only after Kathleen says it looks good:** commit with a short German message (`git add -A && git commit -m "…"`). Kathleen pushes with GitHub Desktop ("Push origin"). Push yourself only if she explicitly asks.
6. Netlify deploys in about 1 minute. Live: https://www.selmazuhause.de

### Don't waste deploys
Each push costs 15 of 300 free Netlify credits per month. Collect several small changes, then push once, at most about 10–15 pushes per month. Remind Kathleen of this if she wants to push many tiny changes.

## Where content lives

| What | File |
|---|---|
| Start, Leistungen, Ratgeber, Kontakt, Verordnung (`/verordnung-gkv`), Für Ärzt:innen (`/fuer-aerzte`) pages, header, footer | `src/body.html` |
| English page `/en` (since Nov 2026): one core page for English-speaking patients and relatives abroad, "therapy in English on request". Page div `id="en"` with `data-lang="en"` (sets `<html lang="en">`, translates header/footer labels in `export.py`) and `data-landing` (slim header). Linked from the footer ("English") and the Kontakt page; `/` and `/en` point to each other via hreflang (`HREFLANG` in `export.py`). Since 29 Nov 2026 it mirrors the German start page with the same components (trust strip, the three approach cards with the same images, "As early as possible", steps, Kiez tiles, costs, founder profile with portrait), plus prescription checklist, FAQ and contact. When those German sections, images, prices or the founder text change, update `/en` too. Its FAQ is repeated in the page's JSON-LD, so change both together. Keep its facts (costs, districts, contact) in sync with the German pages | `src/body.html`, title/description in `src/content/seo.json` |
| Einzugsgebiet page `/einzugsgebiet` (since 29 Nov 2026): map plus Kiez list, linked as "Karte" from the start page. The map `src/content/karte.svg` is drawn once by `src/karte.py` (official Ortsteil shapes + population density + rivers and lakes from OpenStreetMap, whose credit line under the map must stay; rings around Blockdammweg and Köpenick reach further towards densely populated Kieze, shading only inside the served Kieze). It is not part of the normal build: when the Kieze change, edit `SERVED` in `src/karte.py` and rerun it (download commands at the top of the script) | `src/body.html`, `src/karte.py`, title/description in `src/content/seo.json` |
| Kiezseiten `/parkinson-ergotherapie-<slug>` (since 27 Dec 2026): one page per Kiez, built by `src/kieze.py` from `src/content/kieze.json` (title, description, texts, FAQ, neighbours). Linked from the Stadtteil lists (start page, `/einzugsgebiet`), from each other and `llms.txt`, deliberately not in the main menu or footer (her wish). Each needs its own local text, never a copy with only the name swapped (Google treats that as spam). Charlottenburg is "nach Absprache" and not part of the 21 Stadtteile | `src/content/kieze.json`, `src/kieze.py` |
| Events page `/kiez` (since Dec 2026, menu item "Events"): Infonachmittag "Parkinson & Alltag" for Lichtenberg / Friedrichshain on Mo 15.02.2027, 16:00, oskar, Weitlingstraße 89, together with dPV and HYO. The QR code on the printed flyer points to this URL, so never change it. Texts follow the flyer. Registration only via the Netlify form `anmeldung-kiez` (name, phone or e-mail, number of people); no phone number in the page content (her wish). Illustration `src/img/kiez-illustration.webp`. Registrations must be deleted after the event (promised on the page and in section 6 of the Datenschutzerklärung). The mobile call bar is switched off here (`data-no-callbar`), because it covered the button "Jetzt anmelden". Since 27 Dec 2026 the start page shows a notice for the event (`.event-note` below the trust strip); it hides itself after the time in `data-until`, for a later event change text and date. For a later event, reuse this page or add a new one and point the "Events" menu item to it | `src/body.html`, `src/style.css` (`.kz-*`), title/description in `src/content/seo.json`, form name in `FORM_NAMES` in `src/export.py` |
| FAQ (shown on Start and Leistungen) | `src/faq.html` |
| Ratgeber articles (blog) | `src/content/articles.json` (images: `src/img/art-<slug>.webp`) |
| Info pages: AGB, Verträge, Jobs, Impressum, Datenschutz … | `src/content/pages.json` |
| Downloads (flyer with Verordnungshilfe: `/selma-zuhause-flyer.pdf`) | `src/static/` |
| Online-Beratung per Video: **paused since Nov 2026**, Kathleen doesn't want to promote it for now. Page, footer link, FAQ item ("Ich wohne nicht in Berlin oder Brandenburg …"), the `llms.txt` section and the mention in section 7 of the Datenschutzerklärung are removed; `/online-beratung` redirects (302) to `/kontakt` in `_redirects`. To bring it back, restore them from git history (before commit "Online-Beratung pausiert") and remove the 302 | `src/body.html`, `src/faq.html`, `src/static/llms.txt`, `src/content/pages.json` |
| Videotherapie: **paused since Nov 2026**, RED connect is no longer used. The page `/videotherapie` (in `pages.json`), item 5 on `/patienteninformationen` ("vier Dokumente"), the sentence on `/fuer-aerzte`, section 7 of the Datenschutzerklärung (later sections renumbered) and the `llms.txt` mentions are removed; `/videotherapie` redirects (302) to `/patienteninformationen` in `_redirects`. To bring it back with a new video tool, restore them from git history (before commit "Videotherapie pausiert"), replace RED connect with the new provider everywhere (also in the Patienteninformation Datenschutz) and remove the 302 | `src/content/pages.json`, `src/body.html`, `src/static/llms.txt` |
| Appointments (Hausbesuch) | **No online booking since Nov 2026.** Kathleen removed Doctolib from the whole site because booking there was too complicated for her visitors and requests dropped. Buttons say "Rückruf anfordern" (→ `/kontakt`) and "Anrufen: 030 3758 0867". Don't add booking links again unless she asks |
| Workshops: **paused since Oct 2026**, pages not built, old URLs redirect (301 since Nov 2026, so Google drops the old results) in `_redirects`. To bring them back, restore the overview page and `{{WS_…}}` placeholders in `body.html` and the `workshops` calls in `build.py` from git history (before commit "Workshops pausiert"), then remove those 301s and put the workshop paragraph back into section 6 of the Datenschutzerklärung (git history) | `src/content/workshops.json`, `src/workshops.py` (kept) |
| Page titles, meta descriptions, noindex (SEO) | `src/content/seo.json` |
| Design (colors, spacing) | `src/style.css`, documented in `SELMA-Design-System.md` |
| Images | `src/img/` (use `.webp`, about 1600 px max width). Browsers cache `/img/*` for 30 days (`netlify.toml`), so **a replaced image needs a new filename**, otherwise returning visitors keep seeing the old one |
| Text for AI search engines | `src/static/llms.txt` (update it when services, prices or contact data change) |
| Redirects | `src/static/_redirects` |

## Rules

- **SEO: never change existing URLs** (`/leistungen`, `/blog-posts/<slug>`, `/posts-categories/<slug>` …). If a page must move, add a 301 in `src/static/_redirects`.
- Tone of Ratgeber articles (her wishes, 27 Dec 2026, pattern: `/blog-posts/feinmotorik-parkinson-tipps`): short sentences and little text, because some readers have cognitive impairments; overview first; no study names in the running text, sources at the very end (folded in `<details>`). Written for adults: no jokes, no childish pictures, never condescending or all-knowing ("gibt einen kleinen Einblick", "kann helfen", not "erklärt, woran es liegt").
- New article: three things are needed.
  1. The text goes in `src/content/articles.json` (`slug`, `title`, `category`, `categoryHref`, `html`, `docTitle`, `metaDesc`).
  2. Its card and image data go in `src/blog.py`: add the slug to `ORDER` (first = featured) and an entry to `META` (category slug, author "Kathleen Olstedt", thumbnail, hero size, alt text, excerpt).
  3. Images go in `src/img/`: `art-<slug>.webp` (hero) and a thumbnail `blog-<name>.webp`.
  Copy an existing article as the pattern, then rebuild.
- **Keep facts consistent everywhere** (pages, FAQ, footer, `llms.txt`):
  - Phone 030 3758 0867
  - info@selmazuhause.de
  - Blockdammweg 63, 10318 Berlin
  - Mo–Fr 9:00–18:00 Uhr
  - Programmablauf (since Dec 2026, "Hilfe zur Selbsthilfe"): Befund at the first home visit, then 5 weeks once a week 90 minutes, then usually a pause (never name its length), then a next round. Since 18 Dec 2026 the start page and `/en` show five phases without a fixed number of weeks (her wish): 1 Befund, 2 Therapieblock ("Therapy block"), 3 Selbstständig weiter, 4 Nächster Durchlauf, 5 Partner bleiben ("Staying partners"); these texts avoid addressing readers directly (her wish). FAQ, `/fuer-aerzte` and `llms.txt` still say five weeks until she decides otherwise. It appears on the start page ("Parkinson & Alltag / Das Programm"), in the FAQ "Wie ist der Ablauf …", on `/en` and in `llms.txt`; change them together. Prescription details (1–2 × wöchentlich, 20 Behandlungen for Privatversicherte, costs "im Monat") are Kathleen's decision, don't change them unasked
  - Einzugsgebiet (since 29 Nov 2026, at most about 30 min by car from Blockdammweg or from Köpenick; the practice address is only Blockdammweg; on the map both points are labelled "Unsere Zentralen" (Kathleen's wording), but never give an address in Köpenick): 21 Stadtteile, Karlshorst, Köpenick, Adlershof, Altglienicke, Baumschulenweg, Biesdorf, Bohnsdorf, Friedrichsfelde, Friedrichshagen, Friedrichshain, Grünau, Johannisthal, Kaulsdorf, Lichtenberg, Mahlsdorf, Niederschöneweide, Oberschöneweide, Plänterwald, Rudow, Rummelsburg, Treptow. No Brandenburg, Tempelhof or south-west Berlin (beyond 30 min); other places on request. In sentences write "rund um Karlshorst und Köpenick", never just "Berliner Osten" (too broad). Since Dec 2026 the region is called "Osten und Südosten Berlins" (English "east and south-east Berlin"), never "Südosten" alone, because Friedrichshain, Lichtenberg, Friedrichsfelde, Rummelsburg, Biesdorf, Kaulsdorf and Mahlsdorf are in the east; always together with "rund um Karlshorst und Köpenick". Heading of `/einzugsgebiet`: "Wir sind aktiv im Osten und Südosten Berlins". In the start page hero, the line under "Ergotherapie im Hausbesuch" says "Im Osten und Südosten Berlins · Stadtteile ansehen" with the link to the Kiez list (her wish, Dec 2026); the kicker above stays "Mobile Ergotherapie in Berlin". Don't name the number of Kieze in visible texts (her wish). On the start page ("Wo wir hinkommen") it is one list without direction headings: Karlshorst and Köpenick first, the rest alphabetical, all tiles white (no highlight, her wish). The list also appears on `/einzugsgebiet` (list and map, `SERVED` in `src/karte.py`), in the JSON-LD `areaServed` (start page and `/en`), in the `/en` text and in `llms.txt`; the start page meta description in `seo.json` says "rund um Karlshorst und Köpenick" (no Kiez list since 27 Dec 2026, the Kiezseiten cover the names). Change them together
  - Statutory co-payment (since 27 Dec 2026): 10 % plus 15 € je Verordnung, with "(neu ab Januar 2027)" (English "(new from January 2027)"); Hilfsmittel 7,50 to 15 €. On the start page, `/en` (text, FAQ and JSON-LD), FAQ, `llms.txt`, Behandlungsvertrag (`pages.json`) and the Feinmotorik article. The note in brackets can be removed later in 2027
- Forms (Netlify Forms: the contact form `erstgespraech` on `/kontakt` and, since Dec 2026, the event registration `anmeldung-kiez` on `/kiez`) and the cookie banner (Silktide, `src/tracking.html`) are GDPR-relevant. Don't change them without being asked. Google Analytics must only load after consent.
- Tracking setup (since Nov 2026): Google Analytics 4 loads after consent to "Analyse" or "Performance". The Google Tag Manager (GTM-KC8MCTHN) loads only after consent to "Werbung" and contains only Google Ads conversion tracking (Google tag AW-18563676386, conversions for clicks on tel: links, mailto: links and the success message `.form-done` of the contact form on `/kontakt`). It is configured in tagmanager.google.com, not in this repo. If the contact form's success message or the phone/email links change, check that these triggers still work. Section 5 of the Datenschutzerklärung describes this.
- When adding a new service or tool that processes personal data, tell Kathleen that the Datenschutzerklärung needs updating.
- Follow `SELMA-Design-System.md`:
  - Atkinson Hyperlegible font, body text at least 18 px, contrast at least 4.5:1.
  - Address readers as "Sie", in a calm and concrete tone.
- Don't add new libraries, frameworks or build tools. The site is plain HTML/CSS/JS built by Python (only dependency: `beautifulsoup4`).
- Check after building: the build prints `built 36 pages` (more if pages were added; `/einzugsgebiet` was added in Nov 2026; the old job ad `/jobs-ergotherapie-berlin` was replaced in Nov 2026 by the general `/jobs` page and redirects there with a 301) with no error.

## If something breaks

- If the build fails with `No module named bs4`, run `python3 -m pip install --user beautifulsoup4`.
- If preview port 8000 is busy, run `python3 src/preview.py 8001`.
- If the build stops with `Directory not empty: '… 2'` (for example `public/assets 2`), macOS/iCloud has made a duplicate folder inside `public/`, because the repo sits on the Desktop, which iCloud syncs. Delete only those duplicates in `public/` (`find public -name '* 2' -prune -exec rm -rf {} +`) and build again. A failed build leaves `public/` half empty, so always check `git status` / `git diff --stat` before committing: if `public/` shows many deleted files, rebuild first. Moving the repo out of the Desktop would stop this, but GitHub Desktop would then need the new location (File → Add Local Repository).
- If a push was wrong, fix it and push again, or undo it with `git revert HEAD` and push. Netlify can also roll back under Deploys → choose an older deploy → "Publish deploy".
