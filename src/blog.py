"""Builds the Ratgeber article pages and category pages from the content exported from selmazuhause.de."""
import json, re
from bs4 import BeautifulSoup, NavigableString, Tag

SRC = str(__import__("pathlib").Path(__file__).parent / "content" / "articles.json")
DATE_ISO, DATE_DE = "2026-09-13", "13. September 2026"

CATS = {
    "medikamente-alltag": "Medikamente & Alltag",
    "grundlagen-leitlinie": "Grundlagen & Leitlinie",
    "hilfsmittel-wohnraum": "Hilfsmittel & Wohnraum",
    "bewegung-training": "Bewegung & Training",
}

# Order as on the live Ratgeber page (featured first, then "Aktuelle Beiträge")
ORDER = [
    "bewegungsroutinen-parkinson",
    "sicher-im-bad-parkinson",
    "parkinson-rollator",
    "feinmotorik-parkinson-tipps",
    "s2k-leitlinie-parkinson-ergotherapie",
    "parkinson-medikamente-nebenwirkungen-alltag",
    "pwr-moves-parkinson-training",
    "freezing-bei-parkinson-hilfsmittel-im-uberblick",
    "lsvt-big",
]

META = {
    "bewegungsroutinen-parkinson": dict(
        cat="bewegung-training", author="Kathleen Olstedt", thumb="blog-routinen.webp", tw=900, th=600,
        date=("2027-01-01", "1. Januar 2027"),
        hero=(1600, 900), alt="Zwei Zeichnungen: Eine Frau beugt sich auf dem Stuhl nach vorn, dann steht sie aufrecht mit offenen Armen",
        excerpt="Ein kleiner Einblick, warum Aufstehen und Losgehen bei Parkinson schwerfallen können, und eine Routine in sechs Schritten mit Bildern."),
    "sicher-im-bad-parkinson": dict(
        cat="hilfsmittel-wohnraum", author="Kathleen Olstedt", thumb="blog-bad.webp", tw=900, th=600,
        date=("2027-01-01", "1. Januar 2027"),
        hero=(1600, 900), alt="Zwei Zeichnungen: Eine Frau sitzt auf einem Drehsitz über der Badewanne, daneben eine Duschecke mit Klappsitz und Haltegriff über Eck",
        excerpt="Haltegriffe, Duschsitz, Drehsitz oder Wannenlift: Oft gibt schon wenig Zubehör im Bad mehr Sicherheit. Und die vertraute Badewanne darf häufig bleiben."),
    "parkinson-rollator": dict(
        cat="hilfsmittel-wohnraum", author="Kathleen Olstedt", thumb="blog-rollator.webp", tw=900, th=600,
        date=("2027-01-01", "1. Januar 2027"),
        hero=(1600, 900), alt="Zwei Zeichnungen: Links läuft der Rollator davon und die Frau beugt sich weit vor, rechts geht sie aufrecht und nah am Rollator",
        excerpt="Umkehrbremse, Schleppbremse, Laserlinie: ein kleiner Einblick, was ein Parkinson-Rollator anders macht und wie man ihn sicher nutzt. Mit Zeichnungen."),
    "feinmotorik-parkinson-tipps": dict(
        cat="bewegung-training", author="Kathleen Olstedt", thumb="blog-haende.webp", tw=1100, th=733,
        date=("2026-11-30", "30. November 2026"),
        hero=(1600, 900), alt="Kathleen Olstedt hält ihren Vortrag am Pult der Deutschen Parkinson Vereinigung. Auf der Leinwand die Folie „Mit Medikamenten geht es zügiger. Aber nicht automatisch geschickter.“",
        excerpt="Knöpfe, Socken, Handy: ein kleiner Einblick, warum Handgriffe bei Parkinson mühsam werden können, und fünf Strategien zum Ausprobieren."),
    "s2k-leitlinie-parkinson-ergotherapie": dict(
        cat="grundlagen-leitlinie", author="Kathleen Olstedt", thumb="blog-leitlinie.webp", tw=1100, th=733,
        date=("2026-11-08", "8. November 2026"),
        hero=(1200, 800), alt="Gedruckte S2k-Leitlinie Parkinson der AWMF auf einem Holztisch",
        excerpt="Selbstständig und sicher zu Hause leben, bedeutsamen Tätigkeiten nachgehen, am Leben teilnehmen: Was die S2k-Leitlinie zur Ergotherapie bei Parkinson empfiehlt und wie SELMA Zuhause das im Hausbesuch umsetzt."),
    "parkinson-medikamente-nebenwirkungen-alltag": dict(
        cat="medikamente-alltag", author="Kathleen Olstedt", thumb="blog-medikamente.webp", tw=900, th=506,
        hero=(1200, 675), alt="Bunte Tabletten und eine umgekippte Medikamentendose auf blauem Grund",
        excerpt="Parkinson-Medikamente wirken. Und sie haben Nebenwirkungen. Was das im Alltag bedeutet und wie Betroffene und Angehörige besser damit umgehen können, wird in diesem Artikel behandelt."),
    "pwr-moves-parkinson-training": dict(
        cat="bewegung-training", author="Kathleen Olstedt", thumb="blog-pwr.webp", tw=900, th=600,
        hero=(1200, 800), alt="Älterer Mann geht mit großem Schritt durch die offene Haustür nach draußen",
        excerpt="PWR!Moves® ist ein Bewegungsprogramm, das speziell für Menschen mit Parkinson entwickelt wurde. Der Artikel erklärt, was dahintersteckt, wie es sich von LSVT BIG® unterscheidet und was die Forschung bisher zeigt."),
    "freezing-bei-parkinson-hilfsmittel-im-uberblick": dict(
        cat="hilfsmittel-wohnraum", author=None, thumb="blog-freezing.webp", tw=900, th=506,
        hero=(1200, 675), alt="Schuhe mit Laser-Aufsatz projizieren grüne Linien auf einen Holzboden",
        excerpt=None),
    "lsvt-big": dict(
        cat="bewegung-training", author=None, thumb="blog-lsvt.webp", tw=900, th=635,
        hero=(1024, 722), alt="Älterer Mann macht im Wohnzimmer einen großen Ausfallschritt mit ausgestreckten Armen",
        excerpt="Wie LSVT BIG® abläuft, was die Forschung bisher zeigt und wie das Training im Alltag helfen kann."),
}

INLINE_IMG = {
    "6a259bbc9193bf3937649765_image.png": ("pwr-uebungen.webp", 1200, 800, "wide",
        "Acht Fotos einer älteren Frau bei PWR!Moves®-Übungen: im Sitzen auf dem Stuhl, im Stehen, im Knien und im Liegen auf der Matte"),
    "6a2597992c253b9e5e2f69ba_1.png": ("pwr-uebersicht.webp", 1600, 809, "wide",
        "Übersicht der vier PWR!Moves®: PWR! Up – Aufrichten und größer werden, Beispiel: vom Stuhl aufstehen, ohne nach vorne zu kippen. "
        "PWR! Rock – Gewicht verlagern und Balance verbessern, Beispiel: im Stehen die Hose anziehen oder nach etwas im Schrank greifen. "
        "PWR! Step – den ersten Schritt erleichtern, Beispiel: den ersten Schritt machen, wenn die Füße „festkleben“. "
        "PWR! Twist – Drehen und Rotieren, Beispiel: sich in der Küche umdrehen oder nachts im Bett wenden."),
    "6a12e98eb4c33bf17f4e13d9_LSVT%20Zertifikat.png": ("lsvt-zertifikat.webp", 420, 300, "small", "Siegel: LSVT BIG® Certified"),
}

# Slides from the talk "Wenn die Hände mal wieder streiken" (dPV-Kreativtag, 13.11.2026), as images in the article
HAENDE_SLIDES = {
    "alltag": "Folie „Das fällt am häufigsten schwer“: Balken für Socken anziehen 79 %, Einkaufstüten öffnen 77 %, Knöpfe 74 %, Touchscreen 72 %, Schreiben 68 %",
    "tablette": "Folie: Mit Medikamenten geht es zügiger, aber nicht automatisch geschickter. Das Tempo wird oft besser, die Fingerkoordination bleibt mühsam. Darum Hand- und Fingerfunktion gezielt üben",
    "kleiner": "Folie: Bewegungen werden von selbst kleiner, bewusst gegensteuern hilft. Die Handschrift „Liebe Grüße aus Berlin“ einmal immer kleiner werdend, einmal gleichmäßig groß",
    "automatik": "Folie: Die Hände brauchen jetzt mehr Platz im Kopf. Ohne Parkinson bleibt beim Zuknöpfen Raum fürs Gespräch, mit Parkinson kann Zuknöpfen allein volle Aufmerksamkeit erfordern. Darum eins nach dem anderen",
    "stress": "Folie: Unter Stress zittern und stocken die Hände. Unter Druck eine zitternde Hand, mit Ruhe eine ruhige Hand. Darum Ruhe statt Druck",
    "darum": "Folie: Hände brauchen Zuwendung",
    "vorbereiten": "Folie Tipp 1 von 5: Platz schaffen. Nur eine Sache, in Ruhe. Warum: Die Hände brauchen den ganzen Kopf",
    "uebung-fokus": "Folie zur kleinen Übung für Tipp 1: Ankommen, atmen, ausrichten",
    "tipp-laser": "Folie Tipp 2 von 5: Aktivieren. Erst weit, dann fein. Zeichnung einer gespreizten Hand mit Laserstrahlen aus den Fingerspitzen",
    "uebung-aktivieren": "Folie zur kleinen Übung für Tipp 2: Fingerflicks, erst eine Faust, dann die Finger weit auf",
    "gross": "Folie Tipp 3 von 5: Power-Wort. „Groß“ sagen, dann bewegen. Sprechblase mit dem Wort „Groß!“",
    "uebung-gross": "Folie zur kleinen Übung für Tipp 3: Achten in die Luft schreiben. Ohne Wort werden sie kleiner, nach jedem „Groß!“ wieder groß",
    "knopf-comic": "Folie Tipp 4 von 5: Ansagen treffen. Comic in fünf Bildern: Eine Frau knöpft ihre Strickjacke mit den Ansagen Große Hand, Greifen, Hingucken, Ansetzen, Durchziehen",
    "tipp-knopf": "Folie zur kleinen Übung für Tipp 4: Faust, Kante, Fläche, laut und im Takt. Zeichnungen einer Hand als Faust, auf der Handkante und flach",
    "streik": "Folie Tipp 5 von 5: Stopp & Go. Hakt es: anhalten, neu starten. Pause-Zeichen",
    "uebung-stopp": "Folie zur kleinen Übung für Tipp 5: schnell tippen, „Stopp!“ sagen, groß neu ansetzen",
    "uebersicht": "Folie: Die fünf Tipps auf einen Blick: Platz schaffen, Aktivieren, Power-Wort, Ansagen, Stopp & Go. Ausprobieren, was wirkt. Jede(r) ist anders",
    "hobbys": "Folie: Hobbys, die die Finger wach halten, von fein bis weniger fein: Stricken, Malen, Instrument spielen, Puzzeln, Arbeiten mit Ton, Gärtnern",
    "hilfsmittel": "Folie Hilfsmittel: Fotos von Magnetknöpfen, einer Knöpfhilfe, einer Strumpfanziehhilfe und Slip-in-Schuhen",
    "merksatz": "Schlussfolie: „Ihre Hände sind das Orchester. Sie dirigieren.“ Darunter Logo und Kontaktdaten von SELMA Zuhause",
}
INLINE_IMG.update({f"haende-{k}.webp": (f"haende-{k}.webp", 1600, 900, "slide", alt) for k, alt in HAENDE_SLIDES.items()})
# Details cut out of the slides, so that nobody has to read small slide text
INLINE_IMG.update({
    "haende-achten.webp": ("haende-achten.webp", 418, 359, "small", "Zeichnung: oben werden die Achten immer kleiner, unten macht das Wort „Groß!“ sie wieder groß"),
    "haende-fingerflicks.webp": ("haende-fingerflicks.webp", 358, 359, "small", "Zeichnung: weit gespreizte Hand mit Laserstrahlen aus den Fingerspitzen"),
    "haende-knopf-schritte.webp": ("haende-knopf-schritte.webp", 1072, 332, "wide", "Fünf Bilder einer Frau beim Knöpfen: Große Hand, Greifen, Hingucken, Ansetzen, Durchziehen"),
})

# Steps in "Bewegungsroutinen, Teil 1": panels from Kathleen's worksheet "Das Große Aufstehen", footprints drawn to match
INLINE_IMG.update({
    "routine-weg.webp": ("routine-weg.webp", 960, 820, "weg", "Zeichnung zweier Strecken: Auf der geraden Strecke „Automatik“ steht ein Warnschild. Darunter führt ein zweiter, bewusster Weg ans Ziel"),
    "routine-kreislauf.webp": ("routine-kreislauf.webp", 960, 640, "step", "Frau sitzt auf einem Stuhl und wippt mit den Füßen"),
    "routine-vorne.webp": ("routine-vorne.webp", 960, 640, "step", "Frau beugt sich auf der Stuhlkante weit nach vorn"),
    "routine-gross.webp": ("routine-gross.webp", 960, 640, "step", "Frau richtet sich auf, die Arme sind weit geöffnet"),
    "routine-stehen.webp": ("routine-stehen.webp", 960, 640, "step", "Zwei Fußabdrücke nebeneinander, beide tragen gleich viel Gewicht"),
    "routine-standbein.webp": ("routine-standbein.webp", 960, 640, "step", "Zwei Fußabdrücke: Das Gewicht wechselt auf ein Bein, der andere Fuß wird frei"),
    "routine-schritt.webp": ("routine-schritt.webp", 960, 640, "step", "Ein Fuß bleibt stehen, der andere macht einen großen Schritt nach vorn"),
})

# Drawings for "Sicher im Bad" (figure from Kathleen's worksheet, bathroom drawn to match)
INLINE_IMG.update({
    "bad-dusche.webp": ("bad-dusche.webp", 1200, 800, "weg", "Zeichnung einer bodengleichen Dusche: Der Boden geht ohne Rand in die Dusche über"),
    "bad-duschecke2.webp": ("bad-duschecke2.webp", 1200, 800, "weg", "Zeichnung einer Duschecke mit vier Nummern: 1 Haltegriff über Eck, 2 Klappsitz an der Wand, 3 Armatur in Reichweite des Sitzes, 4 rutschhemmender Boden"),
    "bad-drehsitz2.webp": ("bad-drehsitz2.webp", 1200, 800, "step", "Eine Frau sitzt auf einem Drehsitz mit seitlichen Griffen auf dem Wannenrand, daneben Armatur und Duschstange, die Füße stehen außen am Boden, ein Pfeil zeigt die Drehung"),
    "bad-lift2.webp": ("bad-lift2.webp", 1200, 800, "step", "Ein Wannenlift in der Badewanne: Der Sitz fährt zwischen Wannenrand und Wannenboden auf und ab, daneben Haltegriff und Duschstange"),
})

# Drawings for "Parkinson-Rollator"
INLINE_IMG.update({
    "rollator-weit.webp": ("rollator-weit.webp", 1200, 800, "weg", "Eine Frau beugt sich weit nach vorn, ihre Füße bleiben zurück, der Rollator rollt davon"),
    "rollator-teile.webp": ("rollator-teile.webp", 1200, 800, "weg", "Zeichnung eines Rollators mit drei Nummern: 1 Umkehrbremse am Griff, 2 Schleppbremse am Hinterrad, 3 Laserlinie am Boden"),
    "rollator-hebel-zu.webp": ("rollator-hebel-zu.webp", 1200, 800, "step", "Der Bremshebel ist an den Griff gezogen, das Rad rollt"),
    "rollator-hebel-los.webp": ("rollator-hebel-los.webp", 1200, 800, "step", "Der Bremshebel ist losgelassen, das Rad steht"),
    "rollator-nah.webp": ("rollator-nah.webp", 1200, 800, "weg", "Eine Frau geht aufrecht und nah am Rollator, ihr Fuß ist zwischen den Hinterrädern"),
})

FREEZING_H2 = {"Was beim Freezing passiert", "Was es gibt, was es kostet", "Wie SELMA Zuhause unterstützt"}
EXT = '<span class="sr-only"> (öffnet in neuem Tab)</span>'
EXT_PDF = '<span class="sr-only"> (PDF, öffnet in neuem Tab)</span>'


def _segments(p):
    """Split a paragraph's children at <br> tags (whitespace-only strings dropped at the edges)."""
    segs, cur = [], []
    for c in list(p.contents):
        if isinstance(c, Tag) and c.name == "br":
            segs.append(cur); cur = []
        else:
            cur.append(c)
    segs.append(cur)
    clean = []
    for s in segs:
        while s and isinstance(s[0], NavigableString) and not s[0].strip(): s = s[1:]
        while s and isinstance(s[-1], NavigableString) and not s[-1].strip(): s = s[:-1]
        clean.append(s)
    return [s for s in clean if s]


def _p(soup, nodes, cls=None):
    p = soup.new_tag("p")
    if cls: p["class"] = cls
    for n in nodes: p.append(n.extract() if hasattr(n, "extract") else n)
    return p


def transform(slug, html):
    html = html.replace("\u200d", "").replace("\xa0", " ").replace("&nbsp;", " ")
    soup = BeautifulSoup(html, "html.parser")

    # Figures -> clean <figure><img></figure> with real alt text and local files
    for fig in soup.find_all("figure"):
        if fig.find("video"): continue
        img = fig.find("img")
        key = img["src"].split("/")[-1]
        name, w, h, size, alt = INLINE_IMG[key]
        new = soup.new_tag("figure", attrs={"class": f"fig fig-{size}"})
        new.append(soup.new_tag("img", attrs={"src": "img/" + name, "width": str(w), "height": str(h), "alt": alt, "loading": "lazy"}))
        cap = fig.find("figcaption")
        if cap: new.append(cap.extract())  # caption written in the article text stays under the image
        fig.replace_with(new)

    # Headings are bold already
    for hd in soup.find_all(["h2", "h3", "h4", "h5", "h6"]):
        for s in hd.find_all("strong"): s.unwrap()
        txt = hd.get_text().strip(); hd.clear(); hd.string = txt

    # "____" separators -> <hr>
    for p in soup.find_all("p"):
        if re.fullmatch(r"_{3,}", p.get_text().strip()): p.replace_with(soup.new_tag("hr"))

    # Trailing <br> and empty paragraphs
    for p in soup.find_all("p"):
        while p.contents and ((isinstance(p.contents[-1], Tag) and p.contents[-1].name == "br") or (isinstance(p.contents[-1], NavigableString) and not p.contents[-1].strip())):
            p.contents[-1].extract()
        if not p.get_text().strip() and not p.find("img"): p.decompose()

    if slug == "freezing-bei-parkinson-hilfsmittel-im-uberblick":
        for p in list(soup.find_all("p")):
            segs = _segments(p)
            if not segs or not (len(segs[0]) == 1 and isinstance(segs[0][0], Tag) and segs[0][0].name == "strong"):
                continue
            title = segs[0][0].get_text().strip()
            if title in FREEZING_H2 and len(segs) == 1:
                h = soup.new_tag("h2"); h.string = title; p.replace_with(h)
                nxt = h.find_next_sibling()
                if nxt is not None and nxt.name == "p" and nxt.get_text().strip() == title:
                    nxt.decompose()  # the live page repeats this heading as a plain line
                continue
            h = soup.new_tag("h3"); h.string = title
            new_nodes = [h]
            body = segs[1:]
            price = None
            if body and len(body[-1]) == 1 and isinstance(body[-1][0], Tag) and body[-1][0].name == "em" and body[-1][0].get_text().strip().startswith("Preis"):
                price = body.pop()
            for seg in body: new_nodes.append(_p(soup, seg))
            if price: new_nodes.append(_p(soup, list(price[0].contents), "price"))
            p.replace_with(*new_nodes)
        # Paragraphs that end with a price line (entry whose text sits in its own <p>)
        for p in list(soup.find_all("p")):
            segs = _segments(p)
            if len(segs) > 1 and len(segs[-1]) == 1 and isinstance(segs[-1][0], Tag) and segs[-1][0].name == "em" and segs[-1][0].get_text().strip().startswith("Preis"):
                price = segs.pop()
                nodes = []
                for i, seg in enumerate(segs):
                    nodes.extend(seg)
                p.replace_with(_p(soup, nodes), _p(soup, list(price[0].contents), "price"))

    if slug == "pwr-moves-parkinson-training":
        # Study citations on their own line
        for p in soup.find_all("p"):
            segs = _segments(p)
            if len(segs) > 1 and len(segs[-1]) == 1 and isinstance(segs[-1][0], Tag) and segs[-1][0].name == "em":
                for br in p.find_all("br"): br.decompose()
                segs[-1][0]["class"] = "cite"
        # "A / B / C" lines after "Typische Alltagssituationen:" -> real lists
        for p in list(soup.find_all("p")):
            prev = p.find_previous_sibling()
            if prev is not None and prev.name == "p" and prev.get_text().strip() == "Typische Alltagssituationen:" and " / " in p.get_text():
                ul = soup.new_tag("ul")
                for item in [t.strip() for t in p.get_text().split(" / ") if t.strip()]:
                    li = soup.new_tag("li"); li.string = item; ul.append(li)
                p.replace_with(ul)

    # Source line under the quote; notes and callouts
    for bq in soup.find_all("blockquote"):
        nxt = bq.find_next_sibling()
        if nxt is not None and nxt.name == "p" and nxt.get_text().strip().startswith("Quelle:"):
            nxt["class"] = "source"
    for p in soup.find_all("p"):
        kids = [c for c in p.contents if not (isinstance(c, NavigableString) and not c.strip())]
        if len(kids) == 1 and isinstance(kids[0], Tag) and kids[0].name == "em" and len(p.get_text()) > 120:
            kids[0].unwrap(); p["class"] = "note"
        elif len(kids) == 1 and isinstance(kids[0], Tag) and kids[0].name == "strong" and len(p.get_text()) > 200:
            kids[0].unwrap(); p["class"] = "callout"

    # Links
    for a in soup.find_all("a"):
        href = a.get("href", "")
        if href == "/kontakt":
            a["href"] = "#kontakt"
            if a.get_text().strip() == "Nachricht schreiben":
                a["class"] = "btn btn-primary"
                a.append(BeautifulSoup('<span class="btn-ic">{{i:arrow}}</span>', "html.parser"))
                par = a.find_parent("p")
                if par is not None: par["class"] = "article-cta"
        elif href.startswith("http"):
            a["target"] = "_blank"; a["rel"] = "noopener"
            a.append(BeautifulSoup(EXT_PDF if href.lower().endswith(".pdf") else EXT, "html.parser"))

    # Heading levels: start at h2 under the page h1, never skip a level
    stack = []  # (original level, new level)
    for h in soup.find_all(["h2", "h3", "h4", "h5", "h6"]):
        o = int(h.name[1])
        while stack and stack[-1][0] >= o: stack.pop()
        new = stack[-1][1] + 1 if stack else 2
        stack.append((o, new))
        h.name = f"h{new}"

    # Only the attributes we set ourselves survive
    allowed = {"a": {"href", "class", "target", "rel"}, "img": {"src", "alt", "width", "height", "loading"}, "figure": {"class"}, "video": {"controls", "preload", "playsinline", "width", "height", "poster", "aria-label"}, "source": {"src", "type"}, "p": {"class"}, "em": {"class"}, "span": {"class"}, "ol": {"class"}, "li": {"class"}}
    for t in soup.find_all(True):
        keep = allowed.get(t.name, set())
        for k in list(t.attrs):
            if k not in keep: del t.attrs[k]
    return str(soup)


def load():
    data = json.load(open(SRC))
    arts = {a["slug"]: a for a in data["articles"]}
    out = []
    for slug in ORDER:
        a = arts[slug]; m = META[slug]
        out.append(dict(slug=slug, title=a["title"], cat=m["cat"], catname=CATS[m["cat"]], **{k: v for k, v in m.items() if k != "cat"}, body=transform(slug, a["html"])))
    return out


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def byline(a):
    parts = []
    if a["author"]: parts.append('<span>{{i:user}}' + a["author"] + '</span>')
    iso, de = a.get("date", (DATE_ISO, DATE_DE))  # per-article date in META, else the shared one
    parts.append('<span>{{i:calendar}}<time datetime="' + iso + '">' + de + '</time></span>')
    return '<p class="byline">' + "".join(parts) + "</p>"


def card(a, delay, chip=True):
    excerpt = f'\n          <p class="excerpt">{esc(a["excerpt"])}</p>' if a["excerpt"] else ""
    chip_html = f'\n          <a class="chip" href="#kategorie-{a["cat"]}">{esc(a["catname"])}</a>' if chip else ""
    return f'''        <li class="post-card rv" style="--d:{delay}ms">
          <div class="media rv-img" style="--d:{delay}ms"><img src="img/{a["thumb"]}" width="{a["tw"]}" height="{a["th"]}" alt="" loading="lazy"></div>{chip_html}
          <h3><a href="#{a["slug"]}">{esc(a["title"])}</a></h3>{excerpt}
          {byline(a)}
        </li>'''


def article_page(a):
    w, h = a["hero"]
    return f'''
<!-- ======================= ARTIKEL: {a["slug"]} ======================= -->
<div data-page data-article data-section="ratgeber" id="{a["slug"]}" data-cat="{esc(a["catname"])}" data-title="{esc(a["title"])} | SELMA Zuhause" hidden>
  <article aria-labelledby="{a["slug"]}-title">
    <header class="article-head bg-mint">
      <div class="wrap">
        <nav class="crumbs" aria-label="Brotkrumen"><ol><li><a href="#ratgeber">Ratgeber</a></li></ol></nav>
        <h1 id="{a["slug"]}-title" class="rv-split" tabindex="-1">{esc(a["title"])}</h1>
        {byline(a)}
      </div>
    </header>
    <div class="wrap article-hero"><div class="media rv-img"><img src="img/art-{a["slug"]}.webp" width="{w}" height="{h}" alt="{esc(a["alt"])}" loading="lazy"></div></div>
    <div class="wrap article-body"><div class="prose">
{a["body"]}
    </div></div>
  </article>
</div>'''


def category_page(cat, arts):
    name = CATS[cat]
    items = [a for a in arts if a["cat"] == cat]
    cards = "\n".join(card(a, i * 120, chip=False) for i, a in enumerate(items))
    return f'''
<!-- ======================= KATEGORIE: {cat} ======================= -->
<div data-page data-section="ratgeber" id="kategorie-{cat}" data-title="{esc(name)} | SELMA Zuhause" hidden>
  <section class="page-head bg-mint" aria-labelledby="kategorie-{cat}-title">
    <div class="wrap">
      <nav class="crumbs" aria-label="Brotkrumen"><ol><li><a href="#ratgeber">Ratgeber</a></li><li><span aria-current="page">{esc(name)}</span></li></ol></nav>
      <h1 id="kategorie-{cat}-title" class="rv-split" tabindex="-1">{esc(name)}</h1>
    </div>
  </section>
  <section class="section" aria-label="Beiträge: {esc(name)}">
    <div class="wrap">
      <ul class="cards-3 posts">
{cards}
      </ul>
    </div>
  </section>
</div>'''


def render():
    arts = load()
    return "\n".join([article_page(a) for a in arts] + [category_page(c, arts) for c in CATS])


if __name__ == "__main__":
    for a in load():
        print("=====", a["slug"], len(a["body"]))
        print(a["body"][:600])
