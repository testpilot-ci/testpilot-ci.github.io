#!/usr/bin/env python3
"""Checks what users.py lets in and what it refuses.

    ./users_test.py

Each case is a users folder with one thing wrong, and the words the refusal
must say, so that no case passes for another reason.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
ns = 'xmlns="http://www.w3.org/2000/svg"'
shape = '<path d="M0 0h10v10z"/>'
line = "Example\thttps://example.com\tlogo.svg\n"


def logo(inside=shape, top='viewBox="0 0 10 10"', before=""):
    return f"{before}<svg {ns} {top}>{inside}</svg>"


def build(files):
    """Builds the two pages with these files as users. Returns whether it
    worked, what was said, and the pages."""
    with tempfile.TemporaryDirectory() as tmp:
        out, users = Path(tmp, "out"), Path(tmp, "users")
        out.mkdir(), users.mkdir()
        for page in ("index.html", "users.html"):
            shutil.copy(here / page, out)
        for name, text in files.items():
            (users / name).write_bytes(text if isinstance(text, bytes) else text.encode())
        done = subprocess.run([here / "users.py", out, users], capture_output=True, text=True)
        return done.returncode == 0, done.stderr, (out / "users.html").read_text(), (out / "index.html").read_text()


# A logo that could do more than draw, and what the refusal says of it.
logos = {
    "a script": (logo("<script>alert(document.domain)</script>" + shape), "has <script>"),
    "onload": (logo(top='viewBox="0 0 10 10" onload="alert(1)"'), "attribute onload"),
    "OnClick": (logo('<path OnClick="alert(1)" d="M0 0h1v1z"/>'), "attribute OnClick"),
    "a page inside": (logo('<foreignObject><body xmlns="http://www.w3.org/1999/xhtml"><iframe src="https://evil.example"/></body></foreignObject>'), "has <foreignObject>"),
    "a picture inside": (logo('<image href="data:image/png;base64,iVBORw0KGgo=" width="10" height="10"/>'), "has <image>"),
    "a style sheet": (logo("<style>@import url(https://evil.example/x.css);</style>" + shape), "has <style>"),
    "a style that fetches": (logo('<path style="fill:url(https://evil.example/p.svg#a)" d="M0 0h1v1z"/>'), "outside itself in style"),
    "a style that hides it": (logo('<path style="fill:u\\72l(https://evil.example/p)" d="M0 0h1v1z"/>'), "outside itself in style"),
    "a fill that fetches": (logo('<path fill="url(https://evil.example/p.svg#a)" d="M0 0h1v1z"/>'), "outside itself in fill"),
    "use of another file": (logo('<use xlink:href="https://evil.example/a.svg#x"/>', 'xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 10 10"'), "outside itself in href"),
    "use of data": (logo('<use href="data:image/svg+xml;base64,PHN2Zy8+#x"/>'), "outside itself in href"),
    "a link": (logo(f'<a href="javascript:alert(1)">{shape}</a>'), "has <a>"),
    "a change of href": (logo('<use href="#a"><set attributeName="href" to="javascript:alert(1)"/></use>'), "has <set>"),
    "text": (logo('<text x="0" y="9">Hi</text>'), "has <text>"),
    "a filter": (logo('<filter id="f"><feImage href="https://evil.example/x.png"/></filter>' + shape), "has <filter>"),
    "another namespace": (logo('<path ev:event="load" d="M0 0h1v1z"/>', 'xmlns:ev="http://www.w3.org/2001/xml-events" viewBox="0 0 10 10"'), "attribute event"),
    "entities": (logo(before='<!DOCTYPE svg [<!ENTITY a "aaaa"><!ENTITY b "&a;&a;&a;&a;">]>'), "a DOCTYPE, an entity"),
    "a file as an entity": (logo(before='<!DOCTYPE svg [<!ENTITY x SYSTEM "file:///etc/passwd">]>'), "a DOCTYPE, an entity"),
    "a style sheet before it": (logo(before='<?xml-stylesheet href="https://evil.example/x.css"?>'), "a DOCTYPE, an entity"),
    "too big": (logo(f'<path d="{"M0 0h10v10z" * 2000}"/>'), "a logo may be 20000"),
    "not closed": (logo('<path d="M0 0">'), "not well formed"),
    "no viewBox": (logo(top='width="10" height="10"'), "needs a viewBox"),
    "no namespace": (f'<svg viewBox="0 0 10 10">{shape}</svg>', "is not an SVG"),
    "not UTF-8": (logo("<title>caf\xe9</title>").encode("latin-1"), "is not UTF-8"),
    "a PNG by another name": (b"\x89PNG\r\n\x1a\n\x00\x00\xff\xfe", "is not UTF-8"),
}
# A line that will not do, with a good logo beside it.
lines = {
    "http": ("Example\thttp://example.com\tlogo.svg\n", "plain https link"),
    "javascript": ("Example\tjavascript:alert(1)\tlogo.svg\n", "plain https link"),
    "a quote in the link": ('Example\thttps://example.com/"onmouseover="alert(1)\tlogo.svg\n', "plain https link"),
    "a logo above the folder": ("Example\thttps://example.com\t../logo.svg\n", "needs a logo in"),
    "a logo that is not there": ("Example\thttps://example.com\tother.svg\n", "needs a logo in"),
    "two fields": ("Example\thttps://example.com\n", "with a tab between them"),
    "spaces for tabs": ("Example https://example.com logo.svg\n", "with a tab between them"),
    "a long name": ("E" * 41 + "\thttps://example.com\tlogo.svg\n", "longer than 40"),
    "the same twice": (line + "example\thttps://example.com\tlogo.svg\n", "is there twice"),
}
# A logo that only draws.
plain = {
    "a gradient": logo('<defs><linearGradient id="g"><stop offset="0" stop-color="#f00"/></linearGradient></defs><path fill="url(#g)" d="M0 0h10v10z"/>'),
    "use of its own shape": logo('<defs><path id="a" d="M0 0h10v10z"/></defs><use xlink:href="#a"/><use href="#a" x="10"/>', 'xmlns:xlink="http://www.w3.org/1999/xlink" xml:space="preserve" viewBox="0,0,20,10"'),
    "a plain style": logo('<path style="fill:#1a6aeb;stroke:none" d="M0 0h30v10z"/>', before='<?xml version="1.0" encoding="UTF-8"?><!-- from a drawing program -->'),
}

wrong = []


def expect(what, right):
    if not right:
        wrong.append(what)


for what, (text, words) in logos.items():
    ok, said, _, _ = build({"list.tsv": line, "logo.svg": text})
    expect(f"a logo with {what} was let in or refused for another reason\n  {said}", not ok and words in said)
for what, (text, words) in lines.items():
    ok, said, _, _ = build({"list.tsv": text, "logo.svg": logo()})
    expect(f"a line with {what} was let in or refused for another reason\n  {said}", not ok and words in said)
ok, said, _, _ = build({"list.tsv": line, "logo.svg": logo(), "extra.svg": logos["a script"][0]})
expect(f"a file that the list does not name was let in\n  {said}", not ok and "extra.svg" in said)
for what, text in plain.items():
    ok, said, page, _ = build({"list.tsv": line, "logo.svg": text})
    expect(f"a logo with {what} was refused\n  {said}", ok and 'src="/users/logo.svg"' in page)

ok, _, page, _ = build({"list.tsv": '<b onclick=alert(1)>R&D</b>\thttps://example.com/a\tlogo.svg\n', "logo.svg": logo()})
expect("a name with markup in it was not escaped", ok and "&lt;b onclick=alert(1)&gt;R&amp;D&lt;/b&gt;" in page and "<b onclick" not in page)

ok, _, page, home = build({"list.tsv": "# nobody yet\n"})
expect("the page with nobody on it does not invite", ok and "Nobody is named here yet" in page and "{{USERS}}" not in page and 'class="user"' not in home)


def several(n):
    return {"list.tsv": "".join(f"Example {i}\thttps://example.com\tlogo-{i}.svg\n" for i in range(n))} | {f"logo-{i}.svg": logo() for i in range(n)}


ok, _, page, home = build(several(5))
expect("five are all on their page and none on the homepage", ok and page.count('class="user"') == 5 and 'class="user"' not in home and "Nobody is named" not in page)
ok, _, page, home = build(several(9))
expect("nine are all on their page and eight on the homepage", ok and page.count('class="user"') == 9 and home.count('class="user"') == 8)

if wrong:
    sys.exit("\n".join(wrong))
print(f"{len(logos) + len(lines) + len(plain) + 5} checks passed")
