#!/usr/bin/env python3
"""Connect the Korean site to the language versions. Safe to run again (idempotent).

- Every Korean page with the site header gets the i18n stylesheet and a compact language menu
  (globe + KO). The menu links to the same page in each language when it exists, otherwise to
  that language's home page.
- Korean pages that have translations get <link rel="alternate" hreflang> tags.
- sitemap.xml gets one <url> per language page (rewritten each run).
Run after build.py: python3 _i18n/korean_pages.py
"""
import re
from pathlib import Path
import importlib.util

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("build", ROOT / "_i18n/build.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)
LANGS, PAGES, BASE = build.LANGS, build.PAGES, build.BASE
FOREIGN = [l for l in LANGS if l != "ko"]

GLOBE = ('<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true" fill="none" stroke="currentColor" '
         'stroke-width="1.8"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.8 2.5 15.2 0 18M12 3c-2.5 2.8-2.5 15.2 0 18"/></svg>')


def menu(page):
    links = []
    for code, (folder, html_lang, hreflang, _, (full, _short)) in LANGS.items():
        if code == "ko":
            href, cur = f"{page}.html", ' aria-current="true"'
        else:
            target = page if page in PAGES else "index"
            href, cur = f"{folder}/{target}.html", ""
        links.append(f'<a href="{href}" hreflang="{hreflang}" lang="{html_lang}"{cur}>{full}</a>')
    return (f'<details class="lang-menu"><summary aria-label="언어 선택 / Language">{GLOBE}<span>KO</span></summary>'
            f'<div class="lang-menu__list">' + "".join(links) + "</div></details>")


def process(path):
    page = path.stem
    html = path.read_text(encoding="utf-8")
    orig = html
    hm = re.search(r"<header>\s*<div class=\"wrap nav\">.*?</header>", html, re.S)
    if not hm:
        return None
    head_html = hm.group(0)
    if 'class="lang-menu"' not in head_html:
        new_head = head_html.replace("</nav>", "</nav>" + menu(page), 1)
        html = html.replace(head_html, new_head, 1)
    if 'href="assets/i18n.css"' not in html:
        css = list(re.finditer(r'<link rel="stylesheet" href="[^"]*">', html))
        if css:
            html = html[:css[-1].end()] + '\n  <link rel="stylesheet" href="assets/i18n.css">' + html[css[-1].end():]
    if page in PAGES and 'hreflang="en" href=' not in html:
        block = build.hreflang_block(page)
        m = re.search(r'<link rel="canonical" href="[^"]*">', html)
        if m:
            html = html[:m.end()] + "\n" + block + html[m.end():]
        else:
            html = html.replace("</head>", block + "\n</head>", 1)
    if html != orig:
        path.write_text(html, encoding="utf-8")
        return True
    return False


def sitemap():
    p = ROOT / "sitemap.xml"
    xml = p.read_text(encoding="utf-8")
    xml = re.sub(r"\s*<url><loc>%s/(en|ja|zh-cn|zh-tw)/[^<]*</loc></url>" % re.escape(BASE), "", xml)
    extra = "".join(f"\n  <url><loc>{build.url_of(l, pg)}</loc></url>" for l in FOREIGN for pg in PAGES)
    xml = xml.replace("\n</urlset>", extra + "\n</urlset>", 1)
    p.write_text(xml, encoding="utf-8")


if __name__ == "__main__":
    changed = [p.name for p in sorted(ROOT.glob("*.html")) if process(p)]
    sitemap()
    print(f"Korean pages updated: {len(changed)}")
