#!/usr/bin/env python3
"""Turn a Korean page into a template (_i18n/templates/<page>.html) and its Korean strings
(_i18n/strings/ko/<page>.json).

- Text: the smallest element whose content holds Korean and holds only inline tags becomes one
  {{key}} (its inner HTML, <br>/<strong>/<a> kept), so a sentence is translated whole.
- Attributes alt, aria-label, title, placeholder and meta content with Korean become {{key}}.
- <option> without value gets value="<Korean label>" so submitted values stay as before.
- The site header and footer become {{@header:<section>}} and {{@footer}}; head gets
  {{@html_lang}}, {{@self_url}}, {{@hreflang}}, {{@og_locale}} and the i18n stylesheet.
Links and asset paths stay as in the Korean page; build.py rewrites them per language.

Usage: python3 _i18n/extract.py page [page ...]   (refuses to overwrite an existing template
       unless --force is given)
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HANGUL = re.compile(r"[가-힣]")
INLINE = {"a", "b", "strong", "em", "i", "span", "small", "br", "mark", "sup", "sub", "u", "s",
          "abbr", "code", "time", "wbr"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source",
        "track", "wbr"}
RAW = {"script", "style"}
ATTRS = ("alt", "aria-label", "title", "placeholder")
TOKEN = re.compile(r"<!--.*?-->|<!doctype[^>]*>|<(/?)([a-zA-Z][a-zA-Z0-9-]*)([^>]*)>", re.S | re.I)


class Node:
    def __init__(self, tag, start, inner_start, parent):
        self.tag, self.start, self.inner_start, self.parent = tag, start, inner_start, parent
        self.inner_end = self.end = None
        self.children = []


def parse(html):
    root = Node("#root", 0, 0, None)
    root.inner_end = root.end = len(html)
    cur, pos = root, 0
    while True:
        m = TOKEN.search(html, pos)
        if not m:
            break
        pos = m.end()
        if m.group(2) is None:
            continue  # comment or doctype
        closing, tag = m.group(1) == "/", m.group(2).lower()
        if closing:
            n = cur
            while n is not root and n.tag != tag:
                n = n.parent
            if n is root:
                continue  # stray end tag
            while cur is not n:  # close unclosed children (e.g. <option>)
                cur.inner_end = cur.end = m.start()
                cur = cur.parent
            n.inner_end, n.end = m.start(), m.end()
            cur = n.parent
            continue
        node = Node(tag, m.start(), m.end(), cur)
        cur.children.append(node)
        if tag in VOID or m.group(3).rstrip().endswith("/"):
            node.inner_end = node.end = m.end()
            continue
        if tag == "option" and cur.tag == "option":  # implicit close
            pass
        if tag in RAW:
            close = re.compile(r"</%s\s*>" % tag, re.I).search(html, m.end())
            node.inner_end, node.end = close.start(), close.end()
            pos = close.end()
            continue
        cur = node
    while cur is not root:
        cur.inner_end = cur.end = len(html)
        cur = cur.parent
    return root


def inline_only(node):
    return all(c.tag in INLINE and inline_only(c) for c in node.children)


def text_of(html, node):
    return re.sub(r"<[^>]+>", "", html[node.inner_start:node.inner_end])


def collect(html, node, out):
    """out: list of (start, end) inner ranges to replace."""
    if node.tag in RAW or node.tag in ("head",):
        return
    if node.tag in ("title",):
        if HANGUL.search(html[node.inner_start:node.inner_end]):
            out.append((node.inner_start, node.inner_end))
        return
    if node.tag != "#root" and node.tag not in VOID and inline_only(node):
        if HANGUL.search(text_of(html, node)):
            out.append((node.inner_start, node.inner_end))
        return
    # mixed: handle direct text runs, then children
    cursor = node.inner_start
    for c in node.children + [None]:
        stop = c.start if c else node.inner_end
        seg = html[cursor:stop]
        if HANGUL.search(seg):
            lead = len(seg) - len(seg.lstrip())
            trail = len(seg) - len(seg.rstrip())
            out.append((cursor + lead, stop - trail))
        if c:
            collect(html, c, out)
            cursor = c.end
    return


def extract(page, force=False):
    src = (ROOT / f"{page}.html").read_text(encoding="utf-8")
    tpl_path = ROOT / "_i18n/templates" / f"{page}.html"
    if tpl_path.exists() and not force:
        sys.exit(f"{tpl_path} exists; use --force")

    html = src
    # 1) header / footer → placeholders (site header is the first <header> holding .nav)
    hm = re.search(r"<header>\s*<div class=\"wrap nav\">.*?</header>", html, re.S)
    if not hm:
        sys.exit(f"{page}: site header not found")
    act = re.search(r'class="active"\s+href="([^"]+)"', hm.group(0)) or re.search(r'href="([^"]+)"\s+class="active"', hm.group(0))
    section = {"company.html": "company", "business.html": "business", "platform.html": "platform",
               "projects.html": "projects", "contact.html": "contact"}.get(act.group(1) if act else "", "none")
    html = html[:hm.start()] + "{{@header:%s}}" % section + html[hm.end():]
    fm = list(re.finditer(r"<footer>.*?</footer>", html, re.S))
    if fm:  # standard site footer; pages with their own footer keep it (its text is extracted)
        f = fm[-1]
        html = html[:f.start()] + "{{@footer}}" + html[f.end():]

    # 2) head: lang, canonical, alternates, stylesheet
    html = html.replace('<html lang="ko">', '<html lang="{{@html_lang}}">', 1)
    html, n = re.subn(r'<link rel="canonical" href="[^"]*">',
                      '<link rel="canonical" href="{{@self_url}}">\n{{@hreflang}}\n{{@og_locale}}', html, count=1)
    if not n:
        html = html.replace("</head>", '  <link rel="canonical" href="{{@self_url}}">\n{{@hreflang}}\n{{@og_locale}}</head>', 1)
    html = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="{{@self_url}}">', html)
    html = re.sub(r'\s*<link rel="alternate" hreflang="[^"]*" href="[^"]*">', "", html)
    last_css = list(re.finditer(r'<link rel="stylesheet" href="[^"]*">', html))[-1]
    html = html[:last_css.end()] + '\n  <link rel="stylesheet" href="assets/i18n.css">' + html[last_css.end():]

    # 3) <option> without value keeps its Korean value
    def opt(m):
        attrs, label = m.group(1), m.group(2)
        if "value=" in attrs or not HANGUL.search(label):
            return m.group(0)
        return f'<option{attrs} value="{label.strip()}">{label}'
    html = re.sub(r"<option([^>]*)>([^<]*)", opt, html)

    strings, n = {}, [0]

    def key():
        n[0] += 1
        return f"t{n[0]:03d}"

    # 4) attributes with Korean
    def attr(m):
        name, val = m.group(1), m.group(2)
        if not HANGUL.search(val):
            return m.group(0)
        k = key()
        strings[k] = val
        return f'{name}="{{{{{k}}}}}"'
    html = re.sub(r'\b(alt|aria-label|title|placeholder|content)="([^"]*)"', attr, html)

    # 5) text
    tree = parse(html)
    ranges = []
    for c in tree.children:
        collect(html, c, ranges)
    # title inside head
    t = re.search(r"<title>(.*?)</title>", html, re.S)
    if t and HANGUL.search(t.group(1)):
        ranges.append((t.start(1), t.end(1)))
    ranges = sorted(set(ranges))
    out, last = [], 0
    for s, e in ranges:
        if s < last:
            continue
        k = key()
        strings[k] = html[s:e].strip()
        out.append(html[last:s])
        out.append("{{%s}}" % k)
        last = e
    out.append(html[last:])
    html = "".join(out)

    left = [m.group(0) for m in re.finditer(r">[^<{]*[가-힣][^<]*<", html)]
    tpl_path.write_text(html, encoding="utf-8")
    ko = ROOT / "_i18n/strings/ko"
    ko.mkdir(parents=True, exist_ok=True)
    # renumber keys in document order
    (ko / f"{page}.json").write_text(json.dumps(strings, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{page}: {len(strings)} strings, section={section}, leftover Korean outside keys={len(left)}")
    for l in left[:5]:
        print("   leftover:", l[:120])


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--force"]
    for p in args:
        extract(p, force="--force" in sys.argv)
