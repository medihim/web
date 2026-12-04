#!/usr/bin/env python3
"""Build language versions of Medihim pages from one template + per-language strings.

Folder layout (folders starting with "_" are not published by GitHub Pages):
  _i18n/templates/<page>.html   HTML with {{key}} placeholders
  _i18n/strings/<lang>/common.json   header, footer, shared labels
  _i18n/strings/<lang>/<page>.json   page text
  _i18n/build.py                this script

Output: en/<page>.html, ja/<page>.html, zh-tw/<page>.html
Korean pages stay as they are in the site root.

Usage: python3 _i18n/build.py            (all pages, all languages)
       python3 _i18n/build.py company-overview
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
    "zh-tw": ("zh-tw", "zh-Hant-TW",  "zh-Hant-TW",  "zh_TW",   ("繁體中文", "繁中")),
}
BUILD_LANGS = ["en", "ja", "zh-tw"]


def url_of(lang, page):
    folder = LANGS[lang][0]
    return f"{BASE}/{folder + '/' if folder else ''}{page}.html"


def rel_href(from_lang, to_lang, page):
    """Relative link from a page in from_lang's folder to the same page in to_lang."""
    src, dst = LANGS[from_lang][0], LANGS[to_lang][0]
    if src == dst:
        return f"{page}.html"
    up = "../" if src else ""
    return f"{up}{dst + '/' if dst else ''}{page}.html"


def lang_switch(cur, page, label):
    links = []
    for code, (_, html_lang, hreflang, _, (full, short)) in LANGS.items():
        current = ' aria-current="true"' if code == cur else ""
        text = full if full == short else f'<span class="ls-full">{full}</span><span class="ls-short">{short}</span>'
        links.append(f'<a href="{rel_href(cur, code, page)}" hreflang="{hreflang}" lang="{html_lang}"{current}>{text}</a>')
    return f'<div class="lang-switch" aria-label="{label}">' + "".join(links) + "</div>"


def hreflang_block(page):
    lines = [f'  <link rel="alternate" hreflang="{v[2]}" href="{url_of(k, page)}">' for k, v in LANGS.items()]
    lines.append(f'  <link rel="alternate" hreflang="x-default" href="{url_of("ko", page)}">')
    return "\n".join(lines)


def og_locale(cur):
    out = [f'  <meta property="og:locale" content="{LANGS[cur][3]}">']
    out += [f'  <meta property="og:locale:alternate" content="{v[3]}">' for k, v in LANGS.items() if k != cur]
    return "\n".join(out) + "\n"


def build(page):
    tpl = (ROOT / "_i18n/templates" / f"{page}.html").read_text(encoding="utf-8")
    for lang in BUILD_LANGS:
        sdir = ROOT / "_i18n/strings" / lang
        strings = json.loads((sdir / "common.json").read_text(encoding="utf-8"))
        strings.update(json.loads((sdir / f"{page}.json").read_text(encoding="utf-8")))
        html = tpl
        # hreflang links: replace the block of <link rel="alternate" hreflang=...> lines
        html = re.sub(r'(  <link rel="alternate" hreflang="[^"]+" href="[^"]+">\n?)+', hreflang_block(page) + "\n", html, count=1)
        special = {
            "@html_lang": LANGS[lang][1],
            "@self_url": url_of(lang, page),
            "@og_locale": og_locale(lang),
            "@lang_switch": lang_switch(lang, page, strings.get("lang_label", "Language")),
        }
        def fill(m):
            key = m.group(1)
            if key in special:
                return special[key]
            if key not in strings:
                raise KeyError(f"{lang}/common.json or {lang}/{page}.json is missing '{key}' (page {page})")
            return strings[key]
        html = re.sub(r"\{\{([@\w]+)\}\}", fill, html)
        out = ROOT / LANGS[lang][0] / f"{page}.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(html, encoding="utf-8")
        print("built", out.relative_to(ROOT))


if __name__ == "__main__":
    pages = sys.argv[1:] or [p.stem for p in (ROOT / "_i18n/templates").glob("*.html")]
    for p in pages:
        build(p)
