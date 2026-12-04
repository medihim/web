#!/usr/bin/env python3
"""Build language versions of Medihim pages from one template + per-language strings.

Folder layout (folders starting with "_" are not published by GitHub Pages):
  _i18n/templates/<page>.html        HTML with {{key}} placeholders (paths as in the Korean page)
  _i18n/strings/<lang>/common.json   header, footer, shared labels
  _i18n/strings/<lang>/<page>.json   page text
  _i18n/strings/ko/<page>.json       Korean source text (reference, written by extract.py)
  _i18n/build.py                     this script

Output: en/, ja/, zh-cn/, zh-tw/ <page>.html. Korean pages stay in the site root.
Links to pages that exist in every language stay inside the language folder; links to
pages that are Korean-only go to the Korean page (../page.html), or to LINK_MAP.

Usage: python3 _i18n/build.py               (all pages, all languages)
       python3 _i18n/build.py business mso  (some pages)
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://www.medihim.com"

LANGS = {
    # code   folder   html lang      hreflang       og locale  switcher label (full, short)
    "ko":    ("",      "ko",          "ko",          "ko_KR",   ("KO", "KO")),
    "en":    ("en",    "en",          "en",          "en_US",   ("EN", "EN")),
    "ja":    ("ja",    "ja",          "ja",          "ja_JP",   ("日本語", "日本")),
    "zh-cn": ("zh-cn", "zh-Hans",     "zh-Hans",     "zh_CN",   ("简体中文", "简中")),
    "zh-tw": ("zh-tw", "zh-Hant-TW",  "zh-Hant-TW",  "zh_TW",   ("繁體中文", "繁中")),
}
BUILD_LANGS = ["en", "ja", "zh-cn", "zh-tw"]
PAGES = sorted(p.stem for p in (ROOT / "_i18n/templates").glob("*.html"))
# Korean-only targets that have a better translated stand-in
LINK_MAP = {}


def url_of(lang, page):
    folder = LANGS[lang][0]
    return f"{BASE}/{folder + '/' if folder else ''}{page}.html"


def rel_href(from_lang, to_lang, page):
    src, dst = LANGS[from_lang][0], LANGS[to_lang][0]
    if src == dst:
        return f"{page}.html"
    up = "../" if src else ""
    return f"{up}{dst + '/' if dst else ''}{page}.html"


def lang_switch(cur, page, label):
    """Desktop: inline pills. Below 1180px: one chip with the current language that opens a list."""
    links = []
    for code, (_, html_lang, hreflang, _, (full, short)) in LANGS.items():
        current = ' aria-current="true"' if code == cur else ""
        links.append(f'<a href="{rel_href(cur, code, page)}" hreflang="{hreflang}" lang="{html_lang}"{current}>{full}</a>')
    cur_short = LANGS[cur][4][1]
    globe = ('<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true" fill="none" stroke="currentColor" '
             'stroke-width="1.8"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.8 2.5 15.2 0 18M12 3c-2.5 2.8-2.5 15.2 0 18"/></svg>')
    return (f'<div class="lang-switch" aria-label="{label}">' + "".join(links) + "</div>"
            f'<details class="lang-menu"><summary aria-label="{label}">{globe}<span>{cur_short}</span></summary>'
            f'<div class="lang-menu__list">' + "".join(links) + "</div></details>")


def hreflang_block(page):
    lines = [f'  <link rel="alternate" hreflang="{v[2]}" href="{url_of(k, page)}">' for k, v in LANGS.items()]
    lines.append(f'  <link rel="alternate" hreflang="x-default" href="{url_of("ko", page)}">')
    return "\n".join(lines)


def og_locale(cur):
    out = [f'  <meta property="og:locale" content="{LANGS[cur][3]}">']
    out += [f'  <meta property="og:locale:alternate" content="{v[3]}">' for k, v in LANGS.items() if k != cur]
    return "\n".join(out)


def header(section, lang, page, s):
    nav = [("company", "company.html", s["nav_company"]), ("business", "business.html", s["nav_business"]),
           ("platform", "platform.html", s["nav_platform"]), ("projects", "projects.html", s["nav_projects"])]
    links = "".join(f'<a{" class=\"active\"" if key == section else ""} href="{href}">{text}</a>' for key, href, text in nav)
    return (f'<header><div class="wrap nav"><a href="index.html"><img class="logo" src="assets/medihim-logo.png" alt="{s["logo_alt"]}"></a>'
            f'<nav class="gnb">{links}</nav>{lang_switch(lang, page, s["lang_label"])}'
            f'<a class="cta" href="contact.html">{s["cta"]}</a><a class="mobile cta" href="contact.html">{s["cta_mobile"]}</a></div></header>')


def footer(s):
    return (f'<footer><div class="wrap foot"><div><img src="assets/medihim-logo.png" style="width:210px;filter:brightness(0) invert(1);opacity:.9" alt="{s["logo_alt"]}"><p>{s["foot_tagline"]}</p></div>'
            f'<div><h4>{s["fh_company"]}</h4><a href="company.html">{s["f_about"]}</a><a href="mission-vision.html">{s["f_mission"]}</a><a href="history.html">{s["f_history"]}</a></div>'
            f'<div><h4>{s["fh_business"]}</h4><a href="business.html">{s["f_services"]}</a><a href="platform.html">{s["f_platform"]}</a><a href="projects.html">{s["f_projects"]}</a></div>'
            f'<div><h4>{s["fh_contact"]}</h4><a href="partner-inquiry.html">{s["f_partner"]}</a><a href="institution-investment.html">{s["f_inst"]}</a>'
            f'<a href="{s["ippeo_url"]}" target="_blank" rel="noopener">{s["f_patients"]}</a></div></div></footer>')


def rewrite_paths(html):
    """Asset paths up one folder; Korean-only pages to the Korean page."""
    html = re.sub(r'(["\'(\s,])assets/', r"\1../assets/", html)

    def href(m):
        target, rest = m.group(2), m.group(3)
        if target in PAGES:
            return m.group(0)
        if target in LINK_MAP:
            return f'{m.group(1)}{LINK_MAP[target]}.html{rest}'
        return f'{m.group(1)}../{target}.html{rest}'
    return re.sub(r'(href=")([a-z0-9-]+)\.html([^"]*")', href, html)


def build(page):
    tpl = (ROOT / "_i18n/templates" / f"{page}.html").read_text(encoding="utf-8")
    for lang in BUILD_LANGS:
        sdir = ROOT / "_i18n/strings" / lang
        strings = json.loads((sdir / "common.json").read_text(encoding="utf-8"))
        page_file = sdir / f"{page}.json"
        if not page_file.exists():
            print(f"skip {lang}/{page} (no strings yet)")
            continue
        strings.update(json.loads(page_file.read_text(encoding="utf-8")))
        html = tpl
        # older template style: literal alternate links instead of {{@hreflang}}
        html = re.sub(r'(  <link rel="alternate" hreflang="[^"]+" href="[^"]+">\n?)+', "{{@hreflang}}\n", html, count=1)
        special = {
            "@html_lang": LANGS[lang][1],
            "@self_url": url_of(lang, page),
            "@og_locale": og_locale(lang),
            "@hreflang": hreflang_block(page),
            "@lang_switch": lang_switch(lang, page, strings.get("lang_label", "Language")),
            "@footer": footer(strings),
        }
        missing = []

        def fill(m):
            key = m.group(1)
            if key.startswith("@header:"):
                return header(key.split(":", 1)[1], lang, page, strings)
            if key in special:
                return special[key]
            if key not in strings:
                missing.append(key)
                return m.group(0)
            return strings[key]
        html = re.sub(r"\{\{([@\w:-]+)\}\}", fill, html)
        if missing:
            raise KeyError(f"{lang}/{page}: missing {missing[:8]}{'…' if len(missing) > 8 else ''}")
        html = rewrite_paths(html)
        out = ROOT / LANGS[lang][0] / f"{page}.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(html, encoding="utf-8")
        print("built", out.relative_to(ROOT))


if __name__ == "__main__":
    for p in (sys.argv[1:] or PAGES):
        build(p)
