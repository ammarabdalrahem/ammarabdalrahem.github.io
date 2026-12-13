#!/usr/bin/env python3
"""
Builds the website into the folder  _site/

    python3 build.py

You normally don't need to run this yourself: GitHub runs it automatically every
time you upload or edit a file (see .github/workflows/deploy.yml).
Run it on your computer only to preview: then open _site/index.html.

Only standard Python is needed (Python 3.8 or newer), nothing to install.
"""
import base64
import datetime as dt
import html
import os
import re
import runpy
import shutil
import sys
from html.parser import HTMLParser
from xml.sax.saxutils import escape as xml_escape
import json

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "_site")
S = runpy.run_path(os.path.join(ROOT, "settings.py"))
PUBS = runpy.run_path(os.path.join(ROOT, "data", "publications.py"))["PUBLICATIONS"]
SITE = S["SITE_URL"].rstrip("/")
NAME = S["NAME"]
LANGS = ("en",)          # the website is in English only
BILINGUAL = False
# settings.py keeps simple English values; the code below reads them per language.
for _k in ("HOME_TITLE", "JOB_TITLE", "AFFILIATION", "SITE_DESCRIPTION"):
    if not isinstance(S[_k], dict):
        S[_k] = {"en": S[_k]}
S["MENU"] = [(m[0], m[1], m[1]) if len(m) == 2 else m for m in S["MENU"]]
for _n in S.get("NEWS", []):
    _n.setdefault("label_en", _n.get("label", "")); _n.setdefault("text_en", _n.get("text", ""))
PERSON_ID = SITE + "/#person"

WORDS = {
    "en": dict(share="Share", tools="Translate", translate_h="Translate with Google", language="Language", other="Other languages (Google Translate)",
               print="Print this page", legal="Legal notice", menu="Menu",
               back_pubs="← Back to publications", back_blog="← Back to the blog", details="Details",
               view_paper="View paper", view_preprint="View preprint", pdf="PDF", cite="How to cite",
               article="Journal article", preprint="Preprint", chapter="Book chapter", read_more="Read more",
               only_en="This post is only available in English.", name="Your name", your_email="Your email",
               subject="Subject", send="Send", write="Write email", skip="Skip to content",
               hint_mail="This opens your own email app with the message ready to send.",
               hint_service="Your message is sent directly to me.", no_posts="No posts yet.",
               analytics_none="This website does not count visitors.",
               analytics_gc="To count visits, this website uses GoatCounter, which does not use cookies and does not "
                            "store personal data (https://www.goatcounter.com).",
               youtube="Watch on YouTube", posts_feed="Blog (RSS)", news="Latest news",
               news_article="New paper", news_preprint="New preprint", news_chapter="New book chapter", news_post="New blog post",
               form_mail="If you write to me by email, I use your message only to reply to you.",
               form_service="Messages sent with the contact form are delivered to me by Formspree "
                            "(https://formspree.io, a service based in the USA). I use them only to reply to you."),
    "fr": dict(share="Partager", tools="Traduire", translate_h="Traduire avec Google", language="Langue", other="Autres langues (Google Traduction)",
               print="Imprimer la page", legal="Mentions légales", menu="Menu",
               back_pubs="← Retour aux publications", back_blog="← Retour au blog", details="Détails",
               view_paper="Voir l'article", view_preprint="Voir le preprint", pdf="PDF", cite="Comment citer",
               article="Article de revue", preprint="Preprint", chapter="Chapitre d'ouvrage", read_more="Lire la suite",
               only_en="Ce billet n'existe qu'en anglais.", name="Votre nom", your_email="Votre e-mail",
               subject="Objet", send="Envoyer", write="Rédiger l'e-mail", skip="Aller au contenu",
               hint_mail="Votre application de messagerie s'ouvre avec le message prêt à envoyer.",
               hint_service="Votre message m'est envoyé directement.", no_posts="Aucun billet pour l'instant.",
               analytics_none="Ce site ne compte pas les visiteurs.",
               analytics_gc="Pour compter les visites, ce site utilise GoatCounter, qui n'utilise pas de cookies et ne "
                            "conserve pas de données personnelles (https://www.goatcounter.com).",
               youtube="Regarder sur YouTube", posts_feed="Blog (RSS)", news="Dernières nouvelles",
               news_article="Nouvel article", news_preprint="Nouveau preprint", news_chapter="Nouveau chapitre", news_post="Nouveau billet de blog",
               form_mail="Si vous m'écrivez par e-mail, j'utilise votre message uniquement pour vous répondre.",
               form_service="Les messages envoyés avec le formulaire de contact me sont transmis par Formspree "
                            "(https://formspree.io, un service basé aux États-Unis). Je les utilise uniquement pour vous répondre."),
}
MONTHS_FR = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre",
             "octobre", "novembre", "décembre"]
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
             "October", "November", "December"]

ICON = {
    "scholar": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 3 1 9l11 6 9-4.9V17h2V9L12 3zm-6.8 9.2v3.3c0 1.9 3 3.5 6.8 3.5s6.8-1.6 6.8-3.5v-3.3L12 16l-6.8-3.8z"/></svg>',
    "researchgate": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="2" width="20" height="20" rx="3" fill="currentColor"/><text x="12" y="16.5" text-anchor="middle" font-size="10" font-weight="700" font-family="Arial,sans-serif" fill="#fff">RG</text></svg>',
    "orcid": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="currentColor"/><text x="12" y="16" text-anchor="middle" font-size="10" font-weight="700" font-family="Arial,sans-serif" fill="#fff">iD</text></svg>',
    "linkedin": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9.5h4V21H3zM9.5 9.5h3.8v1.6h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6V21h-4v-5.1c0-1.2 0-2.8-1.7-2.8s-2 1.3-2 2.7V21h-4z"/></svg>',
    "github": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-3.2 19.5c.5.1.7-.2.7-.5v-1.7c-2.8.6-3.4-1.3-3.4-1.3-.4-1.2-1.1-1.5-1.1-1.5-.9-.6.1-.6.1-.6 1 .1 1.5 1 1.5 1 .9 1.5 2.3 1.1 2.9.8.1-.6.3-1.1.6-1.3-2.2-.3-4.6-1.1-4.6-5 0-1.1.4-2 1-2.7-.1-.3-.4-1.3.1-2.7 0 0 .8-.3 2.8 1a9.6 9.6 0 0 1 5 0c1.9-1.3 2.8-1 2.8-1 .5 1.4.2 2.4.1 2.7.6.7 1 1.6 1 2.7 0 3.9-2.4 4.7-4.6 5 .4.3.7.9.7 1.9V21c0 .3.2.6.7.5A10 10 0 0 0 12 2z"/></svg>',
    "youtube": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M23 7.2a3 3 0 0 0-2.1-2.1C19 4.6 12 4.6 12 4.6s-7 0-8.9.5A3 3 0 0 0 1 7.2 31 31 0 0 0 .5 12a31 31 0 0 0 .5 4.8 3 3 0 0 0 2.1 2.1c1.9.5 8.9.5 8.9.5s7 0 8.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .5-4.8 31 31 0 0 0-.5-4.8zM9.7 15.1V8.9l5.8 3.1z"/></svg>',
    "email": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M3 5h18a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zm9 7.2L4 7v1.9l8 5.1 8-5.1V7z"/></svg>',
    "bluesky": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M5.3 3.7C7.9 5.6 10.8 9.6 12 12c1.2-2.4 4.1-6.4 6.7-8.3 1.9-1.4 5-2.5 5 1 0 .7-.4 5.9-.6 6.8-.9 3-3.9 3.8-6.6 3.3 4.7.8 5.9 3.5 3.3 6.1-4.9 5-7-1.3-7.6-2.9L12 17.4l-.2.6c-.6 1.6-2.7 7.9-7.6 2.9-2.6-2.6-1.4-5.3 3.3-6.1-2.7.5-5.7-.3-6.6-3.3C.6 10.6.2 5.4.2 4.7c0-3.5 3.1-2.4 5.1-1z"/></svg>',
    "x": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.8 3h3.1l-6.8 7.8L22 21h-6.2l-4.9-6.4L5.3 21H2.2l7.3-8.3L2 3h6.4l4.4 5.8zm-1.1 16.2h1.7L7.4 4.7H5.6z"/></svg>',
    "facebook": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M22 12a10 10 0 1 0-11.6 9.9v-7H7.9V12h2.5V9.8c0-2.5 1.5-3.9 3.8-3.9 1.1 0 2.2.2 2.2.2v2.5h-1.3c-1.2 0-1.6.8-1.6 1.6V12h2.8l-.4 2.9h-2.4v7A10 10 0 0 0 22 12z"/></svg>',
    "whatsapp": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.5 0-3-.4-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.8-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.7.3-.2.3-.9.9-.9 2.2s.9 2.5 1 2.7c.1.2 1.8 2.8 4.4 3.9 1.6.7 2.3.8 3.1.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3z"/></svg>',
    "trophy": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17 3V2H7v1H3v3a4 4 0 0 0 4 4h.4A5 5 0 0 0 11 12.9V16H8v2h-.5v3h9v-3H16v-2h-3v-3.1A5 5 0 0 0 16.6 10h.4a4 4 0 0 0 4-4V3zM5 6V5h2v3a2 2 0 0 1-2-2zm14 0a2 2 0 0 1-2 2V5h2z"/></svg>',
}

esc = lambda s: html.escape(str(s), quote=True)
CUR_PAGE = ' aria-current="page"'
CUR_TRUE = ' aria-current="true"'
EXT_ME = ' rel="me noopener" target="_blank"'
NL = "\n"


# --------------------------------------------------------------------------- reading content
# Markdown converter, bundled in vendor/ so nothing needs to be installed (licence: vendor/markdown-LICENSE.md)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import markdown as _markdown  # noqa: E402

# Markdown features used (full names, so they load from vendor/ without being installed)
MD_EXTENSIONS = ["markdown.extensions." + x for x in
                 ("abbr", "attr_list", "def_list", "fenced_code", "footnotes", "md_in_html", "tables",
                  "nl2br", "sane_lists")]
FIG_RE = re.compile(r'<p>(<img [^>]*?title="([^"]*)"[^>]*?/?>)</p>')


def _figure(m):
    img = re.sub(r' title="[^"]*"', "", m.group(1))
    return "<figure>" + img + "<figcaption>" + m.group(2) + "</figcaption></figure>"


def md_to_html(text, style=""):
    """Turns a Markdown page into HTML, with a few small rules for this website:
    - the first paragraph after the page title (# Title) is the bigger intro line;
    - a picture with a caption, ![description](picture.jpg "Caption"), becomes a figure;
    - list lines written "DATE :: text" become a CV list (dates on the left);
    - style: items -> each "## heading" becomes a block, and the first line under it is shown in grey."""
    html = _markdown.markdown(text, extensions=MD_EXTENSIONS, output_format="html")
    html = re.sub(r"(<h1>.*?</h1>\s*)<p>", r'\1<p class="lead">', html, count=1, flags=re.S)
    html = FIG_RE.sub(_figure, html)
    html = re.sub(r"<li>((?:(?!</?li>).)*?) :: ((?:(?!</?li>).)*?)</li>",
                  r'<li><span class="d">\1</span><p>\2</p></li>', html, flags=re.S)
    html = re.sub(r'<ul>(\s*<li><span class="d">)', r'<ul class="cv">\1', html)
    if style == "items":
        parts = re.split(r"(?=<h2>)", html)
        out = [parts[0]]
        for part in parts[1:]:
            part = part.replace("<h2>", '<h2 class="h3">', 1)
            part = re.sub(r"(</h2>\s*)<p>", r'\1<p class="meta">', part, count=1)
            out.append(f'<div class="item">\n{part.strip()}\n</div>\n')
        html = "".join(out)
    return html


def read_page(path):
    """A content file = a comment with 'key: value' lines, then HTML.
    Or a Markdown file (.md): a header between --- lines, then Markdown text."""
    text = open(path, encoding="utf-8").read()
    if path.endswith(".md"):
        meta = {}
        m = re.match(r"\s*---\s*\n(.*?)\n---\s*\n", text, re.S)
        if m:
            for line in m.group(1).splitlines():
                if ":" in line and not line.lstrip().startswith("#"):
                    k, v = line.split(":", 1)
                    k, v = k.strip(), v.strip()
                    meta[k] = v
                    if k in ("title", "description", "summary", "tags"):
                        meta[k + "_en"] = v
            text = text[m.end():]
        return meta, md_to_html(text, meta.get("style", ""))
    meta = {}
    m = re.match(r"\s*<!--(.*?)-->", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        text = text[m.end():]
    return meta, text


class LangFilter(HTMLParser):
    """Keeps one language: removes every element marked lang="<the other one>", and all comments."""
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

    def __init__(self, lang):
        super().__init__(convert_charrefs=False)
        self.other = "fr" if lang == "en" else "en"
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if self.skip:
            if tag not in self.VOID:
                self.skip += 1
            return
        if dict(attrs).get("lang") == self.other:
            if tag not in self.VOID:
                self.skip = 1
            return
        self.out.append(self.get_starttag_text())

    def handle_startendtag(self, tag, attrs):
        if not self.skip and dict(attrs).get("lang") != self.other:
            self.out.append(self.get_starttag_text())

    def handle_endtag(self, tag):
        if self.skip:
            self.skip -= 1
            return
        if tag not in self.VOID:
            self.out.append(f"</{tag}>")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)

    def handle_entityref(self, name):
        if not self.skip:
            self.out.append(f"&{name};")

    def handle_charref(self, name):
        if not self.skip:
            self.out.append(f"&#{name};")

    def handle_comment(self, data):
        pass

    def handle_decl(self, decl):
        self.out.append(f"<!{decl}>")


def keep_lang(body, lang):
    p = LangFilter(lang)
    p.feed(body)
    p.close()
    return re.sub(r"\n{3,}", "\n\n", "".join(p.out)).strip()


# --------------------------------------------------------------------------- small helpers
def page_url(lang, rel):
    rel = "" if rel == "index.html" else rel
    return f"{SITE}/{'fr/' if lang == 'fr' else ''}{rel}"


def nice_date(iso, lang):
    parts = iso.split("-")
    y = parts[0]
    if len(parts) == 1:
        return y
    m = int(parts[1])
    if len(parts) == 2:
        return f"{(MONTHS_FR if lang == 'fr' else MONTHS_EN)[m - 1]} {y}"
    d = int(parts[2])
    return f"{d} {MONTHS_FR[m - 1]} {y}" if lang == "fr" else f"{d} {MONTHS_EN[m - 1]} {y}"


def hide_emails(page):
    """Replace mailto links by an encoded version that site.js turns back into a link."""
    def repl(m):
        before, addr, after, inner = m.group(1), m.group(2), m.group(3), m.group(4)
        user, domain = addr.split("@", 1)
        code = base64.b64encode(addr.encode()).decode()
        inner = inner.replace(addr, f"{user} [at] {domain}")
        return f'<a{before}href="#" data-eml="{code}"{after}>{inner}</a>'
    return re.sub(r'<a([^>]*?)href="mailto:([^"?@\s]+@[^"?\s]+)"([^>]*)>(.*?)</a>', repl, page, flags=re.S)


def csp():
    """Security policy: the browser may only load code, styles, fonts and images from this website
    (plus the optional services switched on in settings.py)."""
    script, connect, img, form = ["'self'"], ["'self'"], ["'self'", "data:"], ["'self'"]
    if S.get("GOATCOUNTER"):
        script.append("https://gc.zgo.at")
        connect.append(f"https://{S['GOATCOUNTER']}.goatcounter.com")
        img.append(f"https://{S['GOATCOUNTER']}.goatcounter.com")
    if S.get("FORMSPREE_ID"):
        connect.append("https://formspree.io")
        form.append("https://formspree.io")
    return (f"default-src 'self'; script-src {' '.join(script)}; style-src 'self'; img-src {' '.join(img)}; "
            f"font-src 'self'; connect-src {' '.join(connect)}; form-action {' '.join(form)}; "
            "base-uri 'self'; object-src 'none'; upgrade-insecure-requests")


def jsonld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, indent=1) + "</script>"


def author_html(authors):
    out = []
    for a in authors:
        a = esc(a)
        a = a.replace("Abdalrahem, A.", "<b>Abdalrahem, A.</b>")
        out.append(a)
    return ", ".join(out)


def pub_link(p):
    if p.get("doi"):
        return "https://doi.org/" + p["doi"]
    return p.get("url", "")


def pub_venue(p):
    v = esc(p["venue"])
    if p["type"] != "chapter":
        if p.get("volume"):
            v += f", vol. {esc(p['volume'])}"
        if p.get("pages"):
            v += f", {esc(p['pages'])}"
    return f"{v} ({p['date'][:4]})"


def citation_text(p):
    authors = ", ".join(p["authors"])
    t = f"{authors} ({p['date'][:4]}). {p['title']}. {p['venue']}"
    if p["type"] != "chapter" and p.get("volume"):
        t += f", {p['volume']}"
    if p["type"] != "chapter" and p.get("pages"):
        t += f", {p['pages']}"
    t += "."
    if pub_link(p):
        t += " " + pub_link(p)
    return t


# --------------------------------------------------------------------------- page template
def render(lang, rel, title, description, body, *, sub=0, main_class="", og_type="website",
           extra_head="", ld=None, canonical=None, has_alt=True, noindex=False, root_abs=False,
           published=None):
    W = WORDS[lang]
    depth = sub + (1 if lang == "fr" else 0)
    P = "/" if root_abs else "../" * depth          # to the site root (assets)
    L = ("/fr/" if lang == "fr" else "/") if root_abs else "../" * sub   # to this language's root
    other = "fr" if lang == "en" else "en"
    alt_rel = (("/" if other == "en" else "/fr/") + ("" if rel == "index.html" else rel)) if root_abs else \
        ((P + "fr/" + rel) if other == "fr" else (P + rel))
    url = page_url(lang, rel)
    canonical = canonical or url
    og_img = f"{SITE}/assets/img/og-{lang}.jpg"
    page_q = re.sub(r"[^A-Za-z0-9._~-]", lambda m: "%%%02X" % ord(m.group()), url)

    head = [f'<meta name="description" content="{esc(description)}">',
            f'<link rel="canonical" href="{esc(canonical)}">']
    if noindex:
        head.append('<meta name="robots" content="noindex">')
    if has_alt and not noindex and BILINGUAL:
        head += [f'<link rel="alternate" hreflang="en" href="{esc(page_url("en", rel))}">',
                 f'<link rel="alternate" hreflang="fr" href="{esc(page_url("fr", rel))}">',
                 f'<link rel="alternate" hreflang="x-default" href="{esc(page_url("en", rel))}">']
    head += [f'<meta property="og:type" content="{og_type}">',
             f'<meta property="og:site_name" content="{esc(NAME)}">',
             f'<meta property="og:title" content="{esc(title)}">',
             f'<meta property="og:description" content="{esc(description)}">',
             f'<meta property="og:url" content="{esc(url)}">',
             f'<meta property="og:image" content="{og_img}">',
             '<meta property="og:image:width" content="1200">',
             '<meta property="og:image:height" content="630">',
             f'<meta property="og:locale" content="{"fr_FR" if lang == "fr" else "en_GB"}">',
             *([f'<meta property="og:locale:alternate" content="{"en_GB" if lang == "fr" else "fr_FR"}">'] if BILINGUAL else []),
             '<meta name="twitter:card" content="summary_large_image">',
             f'<meta name="twitter:title" content="{esc(title)}">',
             f'<meta name="twitter:description" content="{esc(description)}">',
             f'<meta name="twitter:image" content="{og_img}">',
             f'<meta name="author" content="{esc(NAME)}">']
    if published:
        head.append(f'<meta property="article:published_time" content="{published}">')
    if S.get("GOOGLE_SITE_VERIFICATION"):
        head.append(f'<meta name="google-site-verification" content="{esc(S["GOOGLE_SITE_VERIFICATION"])}">')
    if S.get("BING_SITE_VERIFICATION"):
        head.append(f'<meta name="msvalidate.01" content="{esc(S["BING_SITE_VERIFICATION"])}">')

    # Language memory: English pages send French readers to the French page (first visit or chosen),
    # French pages send readers who chose English back. Search engines are not redirected.
    if not root_abs and has_alt and BILINGUAL:
        redirect = f'<script src="{P}assets/js/lang.js" data-alt="{esc(alt_rel)}" data-lang="{lang}"></script>'
    else:
        redirect = ""

    gc = ""
    if S.get("GOATCOUNTER"):
        gc = f'<script data-goatcounter="https://{esc(S["GOATCOUNTER"])}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'

    # menu
    file_name = rel.split("/")[-1]
    section = "publications.html" if rel.startswith("publications/") else ("blog.html" if file_name.startswith("blog-") else file_name)
    menu = "".join(
        f'<li><a href="{L}{f}"{CUR_PAGE if f == section else ""}>{esc(en if lang == "en" else fr)}</a></li>'
        for f, en, fr in S["MENU"])
    lang_links = (f'<a href="{(alt_rel if lang == "fr" else "#")}" data-lang="en" hreflang="en" lang="en"'
                  f'{CUR_TRUE if lang == "en" else ""}>EN</a><span>|</span>'
                  f'<a href="{(alt_rel if lang == "en" else "#")}" data-lang="fr" hreflang="fr" lang="fr"'
                  f'{CUR_TRUE if lang == "fr" else ""}>FR</a>')
    if not BILINGUAL:
        lang_links = ""
    elif not has_alt and not root_abs:
        lang_links = (f'<a href="{P}{rel}" data-lang="en" hreflang="en" lang="en">EN</a><span>|</span>'
                      f'<a href="#" data-lang="fr" lang="fr" aria-current="true">FR</a>')

    # sidebar
    org = "".join(f"<span>{esc(x)}</span>" for x in S["AFFILIATION"][lang])
    profiles = "".join(
        f'<li>{ICON.get(icon, "")}<a href="{esc(link)}"{"" if link.startswith("mailto:") else EXT_ME}>{esc(label)}</a></li>'
        for icon, label, link in S["PROFILES"] if link)
    sidebar = (f'<img class="photo" src="{P}assets/img/profile.jpg" alt="{esc(NAME)}" width="210" height="210">'
               f'<p class="name">{esc(NAME)}</p><p class="title">{esc(S["JOB_TITLE"][lang])}</p>'
               f'<p class="org">{org}</p><a class="btn btn-contact" href="{L}contact.html">Contact</a>'
               f'<ul class="profiles">{profiles}</ul>')

    share = (f'<div class="share">{W["share"]}'
             f'<a href="https://bsky.app/intent/compose?text={page_q}" target="_blank" rel="noopener" aria-label="Bluesky">{ICON["bluesky"]}</a>'
             f'<a href="https://twitter.com/intent/tweet?url={page_q}" target="_blank" rel="noopener" aria-label="X">{ICON["x"]}</a>'
             f'<a href="https://www.linkedin.com/sharing/share-offsite/?url={page_q}" target="_blank" rel="noopener" aria-label="LinkedIn">{ICON["linkedin"]}</a>'
             f'<a href="https://www.facebook.com/sharer/sharer.php?u={page_q}" target="_blank" rel="noopener" aria-label="Facebook">{ICON["facebook"]}</a>'
             f'<a href="https://wa.me/?text={page_q}" target="_blank" rel="noopener" aria-label="WhatsApp">{ICON["whatsapp"]}</a>'
             f'<a href="mailto:?body={page_q}" aria-label="Email">{ICON["email"]}</a></div>')

    targets = [("fr", "Français"), ("ar", "العربية"), ("es", "Español"), ("de", "Deutsch"),
               ("it", "Italiano"), ("pt", "Português"), ("zh-CN", "中文")]
    others = "".join(f'<a href="https://translate.google.com/translate?sl=en&amp;tl={c}&amp;u={page_q}" target="_blank" rel="noopener" lang="{c}">{n}</a>'
                     for c, n in targets if c not in LANGS)
    lang_part = ""
    if BILINGUAL:
        lang_part = (f'<div class="h">{W["language"]}</div>'
                     f'<a href="{alt_rel if lang == "fr" else "#"}" data-lang="en">English</a>'
                     f'<a href="{alt_rel if lang == "en" else "#"}" data-lang="fr">Français</a>')
    tools = (f'<div class="tools"><button type="button" aria-expanded="false" hidden>{W["tools"]}</button><div class="panel">'
             f'{lang_part}<div class="h">{W["translate_h"]}</div>{others}</div></div>')

    lang_div = f'<div class="lang">{lang_links}</div>' if lang_links else ""
    ld_html = jsonld(ld) if ld else ""
    feed = f'{P}{"fr/" if lang == "fr" else ""}feed.xml'

    page = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{csp()}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
{NL.join(head)}
<link rel="icon" href="{P}assets/img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{P}assets/img/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="{esc(NAME)} — Blog" href="{feed}">
<link rel="preload" href="{P}assets/img/banner.jpg" as="image" fetchpriority="high" media="(min-width: 761px)">
<link rel="preload" href="{P}assets/img/banner-small.jpg" as="image" fetchpriority="high" media="(max-width: 760px)">
<link rel="preload" href="{P}assets/fonts/Inter-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{P}assets/css/style.css">
<script src="{P}assets/js/theme.js"></script>
{redirect}
{extra_head}
{ld_html}
{gc}
</head>
<body>
<a class="visually-hidden skip" href="#main">{W["skip"]}</a>
<header class="topbar">
<nav class="in" aria-label="Main">
<a class="brand" href="{L}index.html">{esc(NAME)}</a>
<ul class="menu" id="menu">{menu}</ul>
{lang_div}
<button class="theme" type="button" data-mode="auto" aria-label="Theme"><svg class="i-auto" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 1 0 16z" fill="currentColor"/></svg><svg class="i-dark" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg><svg class="i-light" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>
<button class="burger" type="button" aria-controls="menu" aria-expanded="false">{W["menu"]} ▾</button>
</nav>
</header>
<div class="banner"></div>
<div class="layout">
<aside class="sidebar">{sidebar}</aside>
<main id="main"{f' class="{main_class}"' if main_class else ""}>
{body}
{share}
</main>
</div>
<footer class="foot">
<p>© {dt.date.today().year} {esc(NAME)} · <a href="{L}legal.html">{W["legal"]}</a> · <a href="{feed}">{W["posts_feed"]}</a></p>
</footer>
{tools}
<script src="{P}assets/js/site.js" defer></script>
</body>
</html>
"""
    page = re.sub(r'(href|src)="assets/', lambda m: f'{m.group(1)}="{P}assets/', page)
    page = re.sub(r"\n{2,}", "\n", page)
    return hide_emails(page)


# --------------------------------------------------------------------------- generated parts
def publication_list(lang):
    W = WORDS[lang]
    out = []
    for p in PUBS:
        link = pub_link(p)
        btns = [f'<a class="btn" href="publications/{p["slug"]}.html">{W["details"]}</a>']
        if link:
            btns.append(f'<a class="btn" href="{esc(link)}" target="_blank" rel="noopener">'
                        f'{W["view_preprint"] if p["type"] == "preprint" else W["view_paper"]}</a>')
        if p.get("pdf"):
            btns.append(f'<a class="btn" href="{esc(p["pdf"])}" target="_blank" rel="noopener">{W["pdf"]}</a>')
        out.append(f'<div class="pub">\n<h2 class="h3"><a href="publications/{p["slug"]}.html">{esc(p["title"])}</a></h2>\n'
                   f'<p class="authors">{author_html(p["authors"])}</p>\n'
                   f'<p class="venue">{pub_venue(p)} · {W[p["type"]]}</p>\n'
                   f'<div class="btns">{"".join(btns)}</div>\n</div>')
    return "\n".join(out)


def paper_page(p, lang):
    W = WORDS[lang]
    link = pub_link(p)
    btns = []
    if link:
        btns.append(f'<a class="btn" href="{esc(link)}" target="_blank" rel="noopener">'
                    f'{W["view_preprint"] if p["type"] == "preprint" else W["view_paper"]}</a>')
    if p.get("pdf"):
        btns.append(f'<a class="btn" href="../{esc(p["pdf"])}" target="_blank" rel="noopener">{W["pdf"]}</a>')
    summary = p.get(f"summary_{lang}") or p.get("summary_en", "")
    body = (f'<a class="back" href="../publications.html">{W["back_pubs"]}</a>\n'
            f'<span class="kind">{W[p["type"]]}</span>\n<h1>{esc(p["title"])}</h1>\n'
            f'<p class="authors">{author_html(p["authors"])}</p>\n<p class="meta">{pub_venue(p)}</p>\n'
            + (f'<p class="summary">{esc(summary)}</p>\n' if summary else "")
            + (f'<div class="btns">{"".join(btns)}</div>\n' if btns else "")
            + f'<div class="cite-box"><b>{W["cite"]}</b><br>{esc(citation_text(p))}</div>')

    # Google Scholar tags (English page only, so Scholar sees one page per paper)
    extra = []
    if lang == "en":
        extra.append(f'<meta name="citation_title" content="{esc(p["title"])}">')
        for a in p["authors"]:
            a = re.sub(r"\s*\(.*?\)", "", a)
            extra.append(f'<meta name="citation_author" content="{esc(a)}">')
        extra.append(f'<meta name="citation_publication_date" content="{p["date"].replace("-", "/")}">')
        if p["type"] in ("article", "preprint"):
            extra.append(f'<meta name="citation_journal_title" content="{esc(p["venue"])}">')
            if p.get("volume"):
                extra.append(f'<meta name="citation_volume" content="{esc(p["volume"])}">')
            if p.get("pages"):
                first, _, last = p["pages"].replace("–", "-").partition("-")
                extra.append(f'<meta name="citation_firstpage" content="{esc(first)}">')
                if last:
                    extra.append(f'<meta name="citation_lastpage" content="{esc(last)}">')
        if p.get("doi"):
            extra.append(f'<meta name="citation_doi" content="{esc(p["doi"])}">')
        if p.get("pdf"):
            extra.append(f'<meta name="citation_pdf_url" content="{SITE}/{esc(p["pdf"])}">')
        extra.append(f'<meta name="citation_abstract_html_url" content="{page_url("en", "publications/" + p["slug"] + ".html")}">')

    ld = {"@context": "https://schema.org",
          "@type": "Chapter" if p["type"] == "chapter" else "ScholarlyArticle",
          "headline": p["title"][:110], "name": p["title"],
          "author": [{"@type": "Person", "name": re.sub(r"\s*\(.*?\)", "", a)} if "Abdalrahem, A." != a
                     else {"@type": "Person", "@id": PERSON_ID, "name": NAME} for a in p["authors"]],
          "datePublished": p["date"], "isPartOf": {"@type": "Periodical" if p["type"] != "chapter" else "Book", "name": p["venue"]},
          "url": page_url(lang, "publications/" + p["slug"] + ".html"), "inLanguage": "en"}
    if summary:
        ld["abstract"] = summary
    if link:
        ld["sameAs"] = link
    desc = summary[:155] + ("…" if len(summary) > 155 else "") if summary else p["title"]
    return render(lang, f"publications/{p['slug']}.html", f"{p['title']} — {NAME}", desc, body,
                  sub=1, main_class="paper", og_type="article", extra_head="\n".join(extra), ld=ld)


def blog_list(lang, posts):
    W = WORDS[lang]
    if not posts:
        return f'<p class="muted">{W["no_posts"]}</p>'
    out = []
    for ps in posts:
        m = ps["meta"]
        t = m.get(f"title_{lang}") or m.get("title_en", "")
        summ = m.get(f"summary_{lang}") or m.get("summary_en", "")
        tags = [x.strip() for x in (m.get(f"tags_{lang}") or m.get("tags_en", "")).split(",") if x.strip()]
        tags_html = f'<ul class="tags">{"".join(f"<li>{esc(x)}</li>" for x in tags)}</ul>' if tags else ""
        out.append(f'<article class="post-card">\n<p class="date"><time datetime="{m["date"]}">{nice_date(m["date"], lang)}</time></p>\n'
                   f'<h2 class="h3"><a href="{ps["file"]}">{esc(t)}</a></h2>\n{tags_html}\n<p>{esc(summ)}</p>\n'
                   f'<a class="btn" href="{ps["file"]}">{W["read_more"]}</a>\n</article>')
    return "\n".join(out)


def news_list(lang, posts):
    """'Latest news' on the home page: the newest papers and blog posts, mixed and sorted by date.
    It updates itself: add a paper in data/publications.py or a blog post, and it shows up here."""
    W = WORDS[lang]
    items = []
    for p in PUBS:
        items.append((p["date"], W["news_" + p["type"]], p["title"], f'publications/{p["slug"]}.html'))
    for ps in posts:
        m = ps["meta"]
        items.append((m["date"], W["news_post"], m.get(f"title_{lang}") or m.get("title_en", ""), ps["file"]))
    for n in S.get("NEWS", []):     # optional hand-written news in settings.py
        items.append((n["date"], n.get(f"label_{lang}") or n.get("label_en", ""),
                      n.get(f"text_{lang}") or n.get("text_en", ""), n.get("link", "")))
    if not items:
        return ""
    # A date like "2026" (year only) is sorted as the start of that year.
    items.sort(key=lambda x: (x[0] + "-00-00")[:10], reverse=True)
    out = []
    for date, label, text, link in items[:S.get("NEWS_COUNT", 3)]:
        target = ' target="_blank" rel="noopener"' if link.startswith("http") else ""
        t = f'<a href="{esc(link)}"{target}>{esc(text)}</a>' if link else esc(text)
        out.append(f'<li><p class="news-meta"><time datetime="{date}">{nice_date(date, lang)}</time>'
                   + (f' · {esc(label)}' if label else "") + f'</p>\n<p class="news-text">{t}</p></li>')
    return f'<h2>{W["news"]}</h2>\n<ul class="news">\n' + "\n".join(out) + "\n</ul>"


def contact_form(lang):
    W = WORDS[lang]
    to = base64.b64encode(S["EMAIL"].encode()).decode()
    fid = S.get("FORMSPREE_ID", "").strip()
    action = f' action="https://formspree.io/f/{esc(fid)}" method="POST"' if fid else ""
    email_field = (f'<label>{W["your_email"]}<input id="f-email-from" type="email" name="email" autocomplete="email" required></label>'
                   if fid else "")
    return (f'<form class="msg" id="msg"{action} data-to="{to}">'
            f'<label>{W["name"]}<input id="f-name" name="name" autocomplete="name" required></label>{email_field}'
            + ('<input class="hp" type="text" name="_gotcha" tabindex="-1" autocomplete="off" aria-hidden="true">' if fid else "")
            + f'<label>{W["subject"]}<input id="f-subject" name="_subject"></label>'
            f'<label>Message<textarea id="f-body" name="message" required></textarea></label>'
            f'<button class="btn" type="submit">{W["send"] if fid else W["write"]}</button>'
            f'<p class="muted" id="f-status" role="status">{W["hint_service"] if fid else W["hint_mail"]}</p></form>')


def person_ld(lang):
    same = [link for _, _, link in S["PROFILES"] if link.startswith("http")]
    w = S["WORKS_FOR"]
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "Person", "@id": PERSON_ID, "name": NAME, "url": SITE + "/",
         "image": SITE + "/assets/img/profile.jpg", "jobTitle": S["JOB_TITLE"][lang],
         "description": S["SITE_DESCRIPTION"][lang],
         "worksFor": {"@type": "Organization", "name": w["name"],
                      "parentOrganization": {"@type": "Organization", "name": w["parent"], "url": w["parent_url"]}},
         "alumniOf": [{"@type": "CollegeOrUniversity", "name": n} for n in S["ALUMNI_OF"]],
         "knowsAbout": S["KNOWS_ABOUT"], "knowsLanguage": ["ar", "en", "fr", "es"],
         "address": {"@type": "PostalAddress", "addressLocality": "Montpellier", "addressCountry": "FR"},
         "sameAs": same},
        {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": NAME,
         "inLanguage": list(LANGS), "publisher": {"@id": PERSON_ID}}]}


def write(rel, text):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def rfc822(iso):
    y, m, d = (iso.split("-") + ["01", "01"])[:3]
    return dt.datetime(int(y), int(m), int(d), 9, 0).strftime("%a, %d %b %Y %H:%M:%S +0000")


# --------------------------------------------------------------------------- build
def build():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    if os.path.exists(os.path.join(ROOT, "CNAME")):
        shutil.copy(os.path.join(ROOT, "CNAME"), OUT)

    content_dir = os.path.join(ROOT, "content")
    # Page files: .md (Markdown) or .html. The web page gets the same name, ending in .html
    sources = {}
    for name in sorted(os.listdir(content_dir)):
        if name.startswith("_") or not name.endswith((".md", ".html")):
            continue
        out_name = name.rsplit(".", 1)[0] + ".html"
        if out_name in sources:
            sys.exit(f"Two files make the same page: {sources[out_name]} and {name}. Keep only one.")
        sources[out_name] = name
    files = sorted(sources)
    posts = []
    for f in files:
        if f.startswith("blog-"):
            meta, body = read_page(os.path.join(content_dir, sources[f]))
            posts.append({"file": f, "meta": meta, "body": body})
    posts.sort(key=lambda p: p["meta"].get("date", ""), reverse=True)

    sitemap = []          # (rel, both_languages, lastmod)
    W_an = {"en": WORDS["en"]["analytics_gc" if S.get("GOATCOUNTER") else "analytics_none"],
            "fr": WORDS["fr"]["analytics_gc" if S.get("GOATCOUNTER") else "analytics_none"]}
    yt = next((link for icon, _, link in S["PROFILES"] if icon == "youtube" and link), "")

    for f in files:
        meta, body = read_page(os.path.join(content_dir, sources[f]))
        is_post = f.startswith("blog-")
        only_en = is_post and 'lang="fr"' not in body
        for k, v in {"{{NAME}}": NAME, "{{EMAIL}}": S["EMAIL"], "{{HOST}}": S["HOST"]}.items():
            body = body.replace(k, esc(v))
        body = body.replace("{{ANALYTICS_EN}}", '<span lang="en">%s</span>' % esc(W_an["en"]))
        body = body.replace("{{ANALYTICS_FR}}", '<span lang="fr">%s</span>' % esc(W_an["fr"]))
        fs = "form_service" if S.get("FORMSPREE_ID") else "form_mail"
        body = body.replace("{{FORM_EN}}", '<span lang="en">%s</span>' % esc(WORDS["en"][fs]))
        body = body.replace("{{FORM_FR}}", '<span lang="fr">%s</span>' % esc(WORDS["fr"][fs]))
        body = re.sub(r"<!--\s*PUBLICATION_LIST\s*-->", "@@PUBLICATION_LIST@@", body)
        body = re.sub(r"<!--\s*BLOG_LIST\s*-->", "@@BLOG_LIST@@", body)
        body = re.sub(r"<!--\s*LATEST_NEWS[^>]*-->", "@@LATEST_NEWS@@", body)
        body = re.sub(r"<!--\s*CONTACT_FORM\s*-->", "@@CONTACT_FORM@@", body)
        body = re.sub(r"<!--\s*YOUTUBE_BUTTON[^>]*-->", "@@YOUTUBE@@", body)

        for lang in LANGS:
            W = WORDS[lang]
            b = keep_lang(body, "en" if (only_en and lang == "fr") else lang)
            b = b.replace("@@PUBLICATION_LIST@@", publication_list(lang))
            b = b.replace("@@BLOG_LIST@@", blog_list(lang, posts))
            b = b.replace("@@LATEST_NEWS@@", news_list(lang, posts))
            b = b.replace("@@CONTACT_FORM@@", contact_form(lang))
            b = b.replace("@@YOUTUBE@@", f'<div class="btns"><a class="btn" href="{esc(yt)}" target="_blank" rel="noopener">{W["youtube"]}</a></div>' if yt else "")
            kw = {}
            if f == "index.html":
                title, desc = S["HOME_TITLE"][lang], S["SITE_DESCRIPTION"][lang]
                kw["ld"] = person_ld(lang)
                kw["og_type"] = "profile"
            elif is_post:
                pt = meta.get(f"title_{lang}") or meta["title_en"]
                title = f"{pt} — {NAME}"
                desc = meta.get(f"summary_{lang}") or meta.get("summary_en", "")
                tags = [x.strip() for x in (meta.get(f"tags_{lang}") or meta.get("tags_en", "")).split(",") if x.strip()]
                head = (f'<a class="back" href="blog.html">{W["back_blog"]}</a>\n<h1>{esc(pt)}</h1>\n'
                        f'<p class="date"><time datetime="{meta["date"]}">{nice_date(meta["date"], lang)}</time></p>\n')
                if tags:
                    head += f'<ul class="tags">{"".join(f"<li>{esc(t)}</li>" for t in tags)}</ul>\n'
                if only_en and lang == "fr":
                    head += f'<p class="only-en">{W["only_en"]}</p>\n'
                b = head + b
                kw.update(main_class="post", og_type="article", published=meta["date"],
                          ld={"@context": "https://schema.org", "@type": "BlogPosting", "headline": pt[:110],
                              "description": desc, "datePublished": meta["date"],
                              "author": {"@type": "Person", "@id": PERSON_ID, "name": NAME},
                              "image": f"{SITE}/assets/img/og-{lang}.jpg", "url": page_url(lang, f),
                              "inLanguage": "en" if only_en else lang,
                              "mainEntityOfPage": page_url(lang, f)})
                if only_en and lang == "fr":
                    kw.update(canonical=page_url("en", f), has_alt=False)
            else:
                t = meta.get(f"title_{lang}") or meta.get("title_en", f)
                title = f"{t} — {NAME}"
                desc = meta.get(f"description_{lang}") or meta.get("description_en", S["SITE_DESCRIPTION"][lang])
            out_rel = ("fr/" if lang == "fr" else "") + f
            write(out_rel, render(lang, f, title, desc, b, **kw))
        sitemap.append((f, not only_en, meta.get("date") if is_post else None))

    for p in PUBS:
        for lang in LANGS:
            write(("fr/" if lang == "fr" else "") + f"publications/{p['slug']}.html", paper_page(p, lang))
        sitemap.append((f"publications/{p['slug']}.html", True, None))

    # 404 page (GitHub Pages shows it for unknown addresses)
    body404 = ('<h1>Page not found</h1><p class="lead">This page doesn\'t exist, or it has moved.</p>'
               + ('<p lang="fr">Page introuvable — <a href="/fr/">retour à l\'accueil en français</a>.</p>' if BILINGUAL else '')
               + '<p><a class="btn" href="/">Back to the home page</a></p>')
    write("404.html", render("en", "404.html", f"Page not found — {NAME}", "Page not found.", body404,
                             noindex=True, has_alt=False, root_abs=True))

    # sitemap.xml
    urls = []
    for rel, both, lastmod in sitemap:
        alts = ""
        if both and BILINGUAL:
            alts = (f'\n    <xhtml:link rel="alternate" hreflang="en" href="{xml_escape(page_url("en", rel))}"/>'
                    f'\n    <xhtml:link rel="alternate" hreflang="fr" href="{xml_escape(page_url("fr", rel))}"/>'
                    f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{xml_escape(page_url("en", rel))}"/>')
        for lang in (LANGS if both else ("en",)):
            lm = f"\n    <lastmod>{lastmod}</lastmod>" if lastmod and len(lastmod) == 10 else ""
            urls.append(f"  <url>\n    <loc>{xml_escape(page_url(lang, rel))}</loc>{lm}{alts}\n  </url>")
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
          + "\n".join(urls) + "\n</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")

    # RSS feeds (one per language)
    for lang in LANGS:
        items = []
        for ps in posts:
            m = ps["meta"]
            only_en = 'lang="fr"' not in ps["body"]
            l2 = "en" if only_en else lang
            link = page_url(l2, ps["file"])
            items.append(f"<item><title>{xml_escape(m.get('title_' + l2) or m['title_en'])}</title><link>{link}</link>"
                         f"<guid>{link}</guid><pubDate>{rfc822(m['date'])}</pubDate>"
                         f"<description>{xml_escape(m.get('summary_' + l2) or m.get('summary_en', ''))}</description></item>")
        write(("fr/" if lang == "fr" else "") + "feed.xml",
              '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>'
              f"<title>{xml_escape(NAME)} — Blog</title><link>{page_url(lang, 'blog.html')}</link>"
              f"<description>{xml_escape(S['SITE_DESCRIPTION'][lang])}</description><language>{lang}</language>"
              + "".join(items) + "</channel></rss>\n")

    n = sum(len(fs) for _, _, fs in os.walk(OUT))
    print(f"Done: {n} files in _site/  —  open _site/index.html to preview.")
    if "ammarabdalrahem.github.io" in SITE:
        print("Reminder: check SITE_URL in settings.py matches your real web address.")


if __name__ == "__main__":
    build()
