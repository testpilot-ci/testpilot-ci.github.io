#!/usr/bin/env python3
"""Adds the translations in lang to a built site.

    translate.py _site https://testpilot.ci

Each lang/CODE.po holds the English text of the site, with a translation
below each piece. It becomes the pages in _site/CODE. The build stops for a
language that lacks a piece, or holds one that another does not. The docs
are translated in Testpilot itself. _site/template.pot lists all the text
there is to translate.
"""
import json
import re
import sys
from pathlib import Path

out, site = Path(sys.argv[1]), sys.argv[2]
pages = ["index.html", "docs.html", "download.html", "brand.html", "privacy.html", "users.html"]
# The languages, in the order of the menu.
order = ["en", "pt-BR", "es", "ja", "ko", "fr", "de"]
# Each page in another language says this once, and the privacy page that its
# English binds.
notice = '<div class="wrap legal"><p>This translation is ours and has not been reviewed by a native speaker. Tell us of a mistake at <a href="mailto:product@testpilot.ci">product@testpilot.ci</a>. Some messages of the programs and the blog’s articles are in English only.</p></div>'
binding = "<p>The English text below is the one that binds. It is not translated, as nobody who speaks this language has read a translation.</p>"

# Code, drawings, the help and anything marked translate="no" are left alone.
skip = re.compile(r'(<!--help-->.*?<!--/help-->|<(script|style|pre|svg)\b.*?</\2>|<(\w+)[^>]* translate="no".*?</\3>)', re.S)
text = re.compile(r"(<(title|h[1-3]|p|li|td|a|b|button|span)\b[^>]*>)(.*?)(</\2>)", re.S)
attribute = re.compile(r'((?:aria-label|(?:name="description"|property="og:(?:title|description)") content)=")([^"]*)(")')


def tags(s):
    return sorted(re.findall(r"<[^>]*>?|>", s))


def translate(page, find):
    """Returns the page with each piece of its text replaced by find(text)."""
    def change(before, english, after):
        english = " ".join(english.split())
        return before + find(english) + after if re.search(r"[A-Za-z]", re.sub("<.*?>", "", english)) else before + english + after

    done, last = "", 0
    for m in [*skip.finditer(page), None]:
        part = page[last:m.start() if m else None]
        part = text.sub(lambda t: change(t[1], t[3], t[4]), part)
        part = attribute.sub(lambda a: change(*a.groups()), part)
        done += part + (m[0] if m else "")
        last = m.end() if m else None
    return done


def read(path):
    """Returns the translations in a .po file, and the language's own name."""
    words, quoted = {}, r'"(?:[^"\\]|\\.)*"'
    for block in re.split(r"\n\s*\n", path.read_text()):
        fields = re.findall(rf"^(msgid|msgstr)((?:\s+{quoted})+)", block, re.M)
        entry = {k: "".join(json.loads(s) for s in re.findall(quoted, v)) for k, v in fields}
        if entry.get("msgstr") and "#, fuzzy" not in block:
            words[entry["msgid"]] = entry["msgstr"]
    name = re.search(r"X-Language-Name: (.+)", words.pop("", ""))
    if not name:
        sys.exit(f"{path} does not give X-Language-Name in its header")
    for english, other in words.items():
        # A translation may not bring in markup of its own.
        if tags(english) != tags(other) or ('"' in other and '"' not in english):
            sys.exit(f"{path} changes the tags or quotes in this text\n  {english}\n  {other}")
    return words, name[1].strip()


for p in Path("lang").glob("*.po"):
    if p.stem not in order[1:]:
        sys.exit(f"{p} is not one of the languages, which are {', '.join(order[1:])}")
languages = {code: read(Path(f"lang/{code}.po")) for code in order[1:] if Path(f"lang/{code}.po").exists()}


def menu_of(options, here):
    sign = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 8 6 6M4 14l6-6 2-3M2 5h12M7 2h1M22 22l-5-10-5 10M14 18h6"/></svg>'
    chev = '<svg class="chev" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 4.500 6 7.500 9 4.500"/></svg>'
    return f'<details class="pick sel" translate="no"><summary aria-label="Language">{sign}{here}{chev}</summary><div><nav>{options}</nav></div></details>'


def finish(html, page, here):
    """Adds the language menu, and tells search engines about the others."""
    up = "../" if here != "en" else ""
    menu = links = ""
    if languages:
        names = {"en": "English"} | {code: name for code, (_, name) in languages.items()}
        options = ""
        for code, name in names.items():
            folder = "" if code == "en" else code + "/"
            now = ' aria-current="true"' if code == here else ""
            options += f'<a href="{up}{folder}{page}" lang="{code}"{now} onclick="this.hash=location.hash">{name}</a>'
            url = f"{site}/{folder}{'' if page == 'index.html' else page}"
            links += f'<link rel="alternate" hreflang="{code}" href="{url}">\n'
            if code == "en":
                links += f'<link rel="alternate" hreflang="x-default" href="{url}">\n'
        menu = menu_of(options, names[here])
    html = html.replace("{{NOTICE}}", notice if here != "en" else "").replace("{{BINDING}}", binding if here != "en" else "")
    return html.replace("{{LANGUAGES}}", menu).replace("</head>", links + "</head>", 1)


english, found = {p: (out / p).read_text() for p in pages}, {}
for page, html in english.items():
    translate(finish(html, page, next(iter(languages), "en")), lambda s: found.setdefault(s, s))

# Every language has every piece, and holds what the others hold.
for code, (words, _) in languages.items():
    if missing := [s for s in found if s not in words]:
        sys.exit(f"lang/{code}.po has no translation of\n  " + "\n  ".join(missing))
    for other, (theirs, _) in languages.items():
        if extra := sorted(set(words) - set(theirs)):
            sys.exit(f"lang/{code}.po translates what lang/{other}.po does not\n  " + "\n  ".join(extra))

for code, (words, _) in languages.items():
    (out / code).mkdir(exist_ok=True)
    for page, html in english.items():
        if (out / code / page).exists():
            html = (out / code / page).read_text()
        html = translate(finish(html, page, code), lambda s: words.get(s, s))
        html = html.replace('<html lang="en">', f'<html lang="{code}">')
        html = re.sub(r'((?:href|src|value)=")(assets/|style\.css|\w+\.js|docs-v|blog/)', r"\1../\2", html)
        html = re.sub(rf'((?:rel="canonical" href|og:url" content)="{re.escape(site)}/)', rf"\1{code}/", html)
        (out / code / page).write_text(html)

for path in out.glob("*.html"):
    if path.name == "404.html":
        # It answers for every language, so it offers no other.
        path.write_text(path.read_text().replace("{{LANGUAGES}}", "").replace("{{NOTICE}}", ""))
        continue
    page = path.name if path.name in pages else "docs.html"
    path.write_text(finish(path.read_text(), page, "en"))

# The blog stays in English for good, and its menu says so, and leads to the
# site in each other language.
names = {code: name for code, (_, name) in languages.items()}
options = '<p class="only">The blog is in English only.</p><a href="../" lang="en" aria-current="true">English</a>'
options += "".join(f'<a href="../{code}/" lang="{code}">{name}</a>' for code, name in names.items())
for path in (out / "blog").glob("*.html"):
    path.write_text(path.read_text().replace("{{LANGUAGES}}", menu_of(options, "English") if languages else ""))

header = "Language: CODE\nX-Language-Name: the language's name, in that language\nContent-Type: text/plain; charset=UTF-8\n"
entries = [f'msgid ""\nmsgstr {json.dumps(header)}'] + [f'msgid {json.dumps(s, ensure_ascii=False)}\nmsgstr ""' for s in found]
(out / "template.pot").write_text("\n\n".join(entries) + "\n")
