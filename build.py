from datetime import date
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
PUBLIC = ROOT / "public"
DIST = ROOT / "dist"


class EditorialHTML(HTMLParser):
    """Keep the text editor's formatting and safe links."""
    tags = set("p h2 h3 h4 h5 h6 ul ol li strong b em i u s blockquote pre code a".split())
    void = {"br", "hr"}

    def __init__(self):
        super().__init__()
        self.parts = []
        self.open_tags = []

    def handle_starttag(self, tag, attrs):
        if tag in self.void:
            self.parts.append(f"<{tag}>")
        elif tag in self.tags:
            attributes = ""
            if tag == "a":
                href = (dict(attrs).get("href") or "").strip()
                if href.startswith(("https://", "http://", "mailto:", "tel:", "#")):
                    attributes = f' href="{escape(href, quote=True)}"'
            self.parts.append(f"<{tag}{attributes}>")
            self.open_tags.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in self.open_tags:
            while self.open_tags:
                current = self.open_tags.pop()
                self.parts.append(f"</{current}>")
                if current == tag:
                    break

    def handle_data(self, data):
        self.parts.append(escape(data))

    def result(self):
        for tag in reversed(self.open_tags):
            self.parts.append(f"</{tag}>")
        return "".join(self.parts)


def rich_text(value):
    editor = EditorialHTML()
    editor.feed(value)
    editor.close()
    return editor.result()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def entries(section):
    items = []
    for path in sorted((CONTENT / section).glob("*.json")):
        data = read(path)
        if data.get("visible") is not True:
            continue
        if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", path.stem):
            raise ValueError(f"{path.name}: usa un nome file con lettere minuscole, numeri e trattini")
        data["slug"] = path.stem
        data["published_date"] = date.fromisoformat(data["date"][:10])
        items.append(data)
    return sorted(items, key=lambda item: (-item["published_date"].toordinal(), item["slug"]))


def photo(data, base, eager=False):
    image = data.get("image")
    if not image:
        return ""
    parsed = urlsplit(image)
    source = PUBLIC / parsed.path.lstrip("/")
    if not (image.startswith("/media/") and not parsed.query and not parsed.fragment
            and source.resolve().is_relative_to((PUBLIC / "media").resolve())
            and source.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".avif"}
            and source.is_file()):
        raise ValueError(f"Immagine non valida o assente: {image}")
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return f'<img src="{base}{quote(parsed.path.lstrip("/"))}" alt="{escape(data.get("alt") or "")}" {loading} decoding="async">'


def date_label(item):
    value = item["published_date"]
    months = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()
    return f'<time datetime="{value.isoformat()}">{value.day} {months[value.month - 1]} {value.year}</time>'


def cards(items, section, base):
    if not items:
        return '<p class="empty">Nessun contenuto disponibile al momento.</p>'
    result = []
    for item in items:
        href = f'{base}{section}/{item["slug"]}/'
        image = photo(item, base)
        title = escape(item["title"])
        context = escape(item["category"]) if section == "prodotti" else date_label(item)
        summary = f'<p>{escape(item["summary"])}</p>' if section == "news" else ""
        figure = f'<div class="card-photo">{image}</div>' if image else ""
        result.append(f'<article class="card">{figure}<div class="card-text"><p class="eyebrow">{context}</p><h3><a href="{href}">{title}</a></h3>{summary}</div></article>')
    return '<div class="cards">' + "".join(result) + "</div>"


def page(path, title, body, current, description):
    base = "../" * (len(path.parts) - 1) or "./"
    navigation = [
        ("home", "", "Home"),
        ("prodotti", "prodotti/", "Catalogo"),
        ("news", "news/", "News"),
        ("negozio", "negozio/", "Negozio"),
    ]
    links = []
    for key, url, label in navigation:
        active = ' aria-current="page"' if key == current else ""
        links.append(f'<a href="{base}{url}"{active}>{label}</a>')
    html = f"""<!doctype html>
<html lang="it">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(description)}">
  <title>{escape(title)} | Orlo</title>
  <link rel="stylesheet" href="{base}style.css">
</head>
<body>
  <a class="skip" href="#contenuto">Vai al contenuto</a>
  <header class="site-header"><div class="wrap header-inner">
    <a class="brand" href="{base}" aria-label="Orlo, home">orlo<span>.</span></a>
    <nav aria-label="Navigazione principale">{"".join(links)}</nav>
  </div></header>
  <main id="contenuto" class="wrap">{body}</main>
  <footer class="site-footer"><div class="wrap"><a class="brand" href="{base}">orlo<span>.</span></a><p>Demo di una boutique indipendente</p></div></footer>
</body>
</html>
"""
    destination = DIST / path
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(html, encoding="utf-8")


def build():
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(PUBLIC, DIST)
    products = entries("prodotti")
    news = entries("news")
    home = read(CONTENT / "home.json")
    featured = [item for item in products if item.get("featured") is True]
    selection = (featured or products)[:3]
    notice = f'<p class="notice">{escape(home["notice"])}</p>' if home.get("notice") else ""
    hero = f"""{notice}
    <section class="hero">
      <div class="hero-copy"><p class="eyebrow">Boutique indipendente · Roma</p>
        <h1>{escape(home["title"])}</h1>
        <p>{escape(home["intro"])}</p><a class="button" href="./prodotti/">Sfoglia il catalogo</a>
      </div>
      <div class="hero-photo">{photo(home, "./", eager=True)}</div>
    </section>"""
    home_sections = [hero]
    for items, section, heading, link in [
        (selection, "prodotti", "In vetrina", "Tutto il catalogo"),
        (news[:3], "news", "Dal negozio", "Tutte le news"),
    ]:
        if items:
            home_sections.append(f'<section class="section"><div class="section-head"><h2>{heading}</h2><a href="./{section}/">{link} <span aria-hidden="true">↗</span></a></div>{cards(items, section, "./")}</section>')
    page(Path("index.html"), home["title"], "".join(home_sections), "home", home["intro"])

    for section, items, heading, description in [
        ("prodotti", products, "Catalogo", "I capi e gli accessori da scoprire in negozio."),
        ("news", news, "News", "Nuovi arrivi e appuntamenti in boutique."),
    ]:
        intro = f'<div class="page-intro"><h1>{heading}</h1><p>{description}</p></div>'
        page(Path(section, "index.html"), heading, intro + cards(items, section, "../"), section, description)
        for item in items:
            label = escape(item["category"]) if section == "prodotti" else date_label(item)
            image = photo(item, "../../", eager=True)
            figure = f'<figure class="detail-photo">{image}</figure>' if image else ""
            action = '<p><a class="button" href="../../negozio/">Scopri il negozio</a></p>' if section == "prodotti" else ""
            body = f"""<article class="detail">
              <a class="back" href="../">← {heading}</a>
              <header><p class="eyebrow">{label}</p><h1>{escape(item["title"])}</h1></header>
              {figure}<div class="prose">{rich_text(item["body"])}</div>{action}
            </article>"""
            page(Path(section, item["slug"], "index.html"), item["title"], body, "", item.get("summary") or item["title"])

    page(Path("negozio", "index.html"), "Negozio", """<section class="page-intro">
      <h1>Il negozio</h1><p>Orlo è una boutique immaginaria di Roma, creata per questa demo.</p>
      <p>Qui puoi inserire l’indirizzo, gli orari e i recapiti della tua boutique.</p>
      <a class="button" href="../prodotti/">Guarda il catalogo</a>
    </section>""", "negozio", "Scopri la boutique Orlo a Roma.")


if __name__ == "__main__":
    build()
    print("Sito generato in dist/")
