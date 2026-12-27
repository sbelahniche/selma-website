"""Builds one page per Kiez (/parkinson-ergotherapie-<slug>) from content/kieze.json.
Every page needs its own local text: near-identical copies count as spam ("doorway pages") for Google."""
import json, pathlib, re

DATA = json.loads((pathlib.Path(__file__).parent / "content" / "kieze.json").read_text())
SITE = "https://www.selmazuhause.de"
PRE = "parkinson-ergotherapie-"
# Stadtteil -> its Kiez page (own page first, otherwise the page that covers it)
LINKS = {n: PRE + k["slug"] for k in reversed(DATA) for n in k["near"]}
LINKS.update({k["name"]: PRE + k["slug"] for k in DATA})


def _plain(s):
    return re.sub(r"<[^>]+>", "", s)


def page(k):
    pid, n = PRE + k["slug"], k["name"]
    url = f"{SITE}/{pid}"
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Service", "@id": url + "#leistung", "name": f"Ergotherapie bei Parkinson im Hausbesuch in Berlin-{n}",
         "serviceType": "Ergotherapie bei Parkinson", "description": k["desc"], "url": url,
         "provider": {"@type": "MedicalBusiness", "@id": SITE + "/#praxis", "name": "SELMA Zuhause", "url": SITE + "/", "telephone": "+49 30 37580867",
                      "address": {"@type": "PostalAddress", "streetAddress": "Blockdammweg 63", "postalCode": "10318", "addressLocality": "Berlin", "addressCountry": "DE"}},
         "areaServed": [{"@type": "AdministrativeArea", "name": x, "containedInPlace": {"@type": "City", "name": "Berlin"}} for x in [n] + k["near"]]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": _plain(a)}} for q, a in k["faq"]]}]}
    paras = "".join(f"<p>{t}</p>\n      " for t in k["text"])
    focus = "".join(f"<li>{t}</li>" for t in k["focus"])
    faq = "".join(f"<h3>{q}</h3><p>{a}</p>\n      " for q, a in k["faq"])
    others = ", ".join(f'<a href="#{PRE}{o["slug"]}">{o["name"]}</a>' for o in DATA if o is not k)
    slug, art = k["art"]
    net = "".join(f"<p>{t}</p>\n      " for t in k["net"])
    events = '<p>Zum Kennenlernen und Austauschen gibt es Veranstaltungen wie „Parkinson &amp; Alltag“ in Lichtenberg für Betroffene und Angehörige.</p>\n      <p class="more-link"><a href="#kiez">Zur Veranstaltung{{i:arrow}}</a></p>\n      ' if k.get("events") else ""
    return f'''
<!-- ======================= KIEZSEITE: {n} ======================= -->
<div data-page id="{pid}" data-title="{k["title"]}" data-desc="{k["desc"]}" hidden>
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
  <section class="page-head bg-mint" aria-labelledby="{pid}-title">
    <div class="wrap">
      <p class="eyebrow rv">Hausbesuch in Berlin-{n}</p>
      <h1 id="{pid}-title" class="rv-split" tabindex="-1">Ergotherapie bei Parkinson in {n}</h1>
      <p class="lead rv" style="--d:120ms">{k["lead"]}</p>
      <div class="btn-row rv" style="--d:180ms">
        <a class="btn btn-primary" href="tel:+493037580867">Anrufen: 030 3758 0867<span class="btn-ic">{{{{i:phone}}}}</span></a>
        <a class="btn btn-ghost" href="#kontakt">Rückruf anfordern</a>
      </div>
    </div>
  </section>
  <section class="section" aria-labelledby="{pid}-alltag">
    <div class="wrap"><div class="prose">
      <h2 id="{pid}-alltag">{k["h"]}</h2>
      {paras}<h2>Woran wir zum Beispiel arbeiten</h2>
      <ul class="checklist">{focus}</ul>
      <p class="more-link"><a href="#leistungen">Alle Leistungen ansehen{{{{i:arrow}}}}</a></p>
      <h2>{k["net_h"]}</h2>
      {net}{events}<h2>So geht es los</h2>
      <p>{k["start"]}</p>
      <p>Mit ärztlicher Verordnung übernimmt die gesetzliche Krankenkasse die Kosten, bis auf die gesetzliche Zuzahlung.</p>
      <p class="more-link"><a href="#verordnung-gkv">Was auf die Verordnung gehört{{{{i:arrow}}}}</a></p>
      <h2>Häufige Fragen in {n}</h2>
      {faq}<h2>Zum Weiterlesen</h2>
      <p class="more-link"><a href="#{slug}">{art}{{{{i:arrow}}}}</a></p>
      <p>Hausbesuche machen wir auch hier: {others}. Alle Stadtteile stehen auf der Seite <a href="#einzugsgebiet">Einzugsgebiet</a>.</p>
      <div class="article-cta"><span>Fragen? Rufen Sie an, auch für Ihre Angehörigen: <a href="tel:+493037580867">030&nbsp;3758&nbsp;0867</a></span><a class="btn" href="#kontakt">Rückruf anfordern<span class="btn-ic">{{{{i:arrow}}}}</span></a></div>
    </div></div>
  </section>
</div>'''


def render():
    return "\n".join(page(k) for k in DATA)


def link_lists(body):
    """Link the Stadtteile in the lists on the start page and /einzugsgebiet to their Kiez page."""
    def one(m):
        return re.sub(r"<li>([^<]+)</li>", lambda x: f'<li><a href="#{LINKS[x[1]]}">{x[1]}</a></li>' if x[1] in LINKS else x[0], m[0])
    de, sep, en = body.partition('<div data-page id="en"')  # the English page keeps a plain list
    return re.sub(r'<ul class="gebiet-list.*?</ul>', one, de, flags=re.S) + sep + en
