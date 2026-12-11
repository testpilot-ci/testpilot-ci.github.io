#!/usr/bin/env python3
"""Draws who uses Testpilot into a built site.

    users.py _site users

users/list.tsv has one line for each company, which is its name, its link and
its logo's file with a tab between them, in the order they were added. They
go on _site/users.html. The homepage shows the first few, once there are
enough. A page marks where they go with <!--users--> and <!--/users-->, and
loses what is between them while there is nobody to show. Until there is
somebody, users.html keeps what is between <!--nobody--> and <!--/nobody-->.

A logo comes from a stranger, so it is checked here, and one that could do
more than draw fails the build.
"""
import html
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

out, users = Path(sys.argv[1]), Path(sys.argv[2])
enough = 6  # the homepage names nobody until this many have asked
shown = 8   # and then this many at most
largest = 20_000  # bytes in a logo

# A logo may only draw. It has no script, text, picture or style sheet in it,
# and nothing in it points outside the file.
shapes = {"svg", "g", "path", "rect", "circle", "ellipse", "line", "polyline", "polygon", "title", "desc",
          "defs", "linearGradient", "radialGradient", "stop", "clipPath", "use"}
svg, xlink, xml = "{http://www.w3.org/2000/svg}", "{http://www.w3.org/1999/xlink}", "{http://www.w3.org/XML/1998/namespace}"


def check(path):
    """Returns how wide a logo is for its height, or says why it will not do."""
    def no(why):
        sys.exit(f"{path} {why}")

    raw = path.read_bytes()
    if len(raw) > largest:
        no(f"is {len(raw)} bytes, and a logo may be {largest}")
    try:
        text = raw.decode()
    except UnicodeDecodeError:
        no("is not UTF-8")
    if re.search(r"<!DOCTYPE|<!ENTITY|<\?xml-stylesheet", text, re.I):
        no("has a DOCTYPE, an entity or a style sheet")
    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        no(f"is not well formed, {e}")
    if root.tag != svg + "svg":
        no("is not an SVG")
    for e in root.iter():
        if not e.tag.startswith(svg) or e.tag[len(svg):] not in shapes:
            no(f"has <{e.tag.split('}')[-1]}>, and a logo may only have plain shapes. Save it as a plain SVG, with its text turned into paths")
        for name, value in e.attrib.items():
            name = name.replace(xlink, "").replace(xml, "")
            if name.startswith("{") or name.lower().startswith("on"):
                no(f"has the attribute {name.split('}')[-1]}, which a plain SVG does not need")
            inside = re.sub(r"url\(\s*#[\w.-]+\s*\)", "", value)
            if name == "href" and not value.startswith("#") or re.search(r"url\(|@|\\|javascript:|data:|https?:|//", inside, re.I):
                no(f"points outside itself in {name}")
    box = (root.get("viewBox") or "").replace(",", " ").split()
    try:
        return float(box[2]) / float(box[3])
    except (IndexError, ValueError, ZeroDivisionError):
        no("needs a viewBox with a width and a height")


def read():
    """Returns each company's name, link, logo and shape."""
    found, seen = [], set()
    for n, line in enumerate((users / "list.tsv").read_text().splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        fields = line.split("\t")
        where = f"{users}/list.tsv line {n}"
        if len(fields) != 3:
            sys.exit(f"{where} needs a name, a link and a logo, with a tab between them")
        name, link, logo = (f.strip() for f in fields)
        if not 0 < len(name) <= 40:
            sys.exit(f"{where} has a name that is empty or longer than 40 letters")
        if not re.fullmatch(r"https://[\w.-]+\.[a-z]{2,}(/[\w./~-]*)?", link):
            sys.exit(f"{where} needs a plain https link, such as https://example.com")
        if not re.fullmatch(r"[a-z0-9-]+\.svg", logo) or not (users / logo).is_file():
            sys.exit(f"{where} needs a logo in {users}, named in small letters, such as my-company.svg")
        if name.lower() in seen or logo in seen:
            sys.exit(f"{where} is there twice")
        seen |= {name.lower(), logo}
        found.append((name, link, logo, check(users / logo)))
    if extra := {p.name for p in users.iterdir()} - seen - {"list.tsv"}:
        sys.exit(f"{users} has files that list.tsv does not name, {', '.join(sorted(extra))}")
    return found


def mark(name, link, logo, shape):
    """A logo sized by its shape, so that wide ones and square ones weigh alike."""
    return (f'<a class="user" href="{html.escape(link)}" rel="nofollow" style="--logo:url(/users/{logo});--w:{shape ** .6:.3f};--h:{shape ** -.4:.3f}">'
            f'<img src="/users/{logo}" alt="" loading="lazy"><b translate="no">{html.escape(name)}</b></a>')


def fill(page, some):
    """Puts these companies where the page shows them, if there are any."""
    marks = "".join(mark(*u) for u in some)
    text = re.sub(r"<!--users-->(.*?)<!--/users-->\n?", lambda m: m[1].replace("{{USERS}}", marks) if some else "", page.read_text(), flags=re.S)
    text = re.sub(r"<!--nobody-->(.*?)<!--/nobody-->\n?", lambda m: "" if some else m[1], text, flags=re.S)
    page.write_text(text)


found = read()
(out / "users").mkdir()
for _, _, logo, _ in found:
    (out / "users" / logo).write_bytes((users / logo).read_bytes())
fill(out / "users.html", found)
fill(out / "index.html", found[:shown] if len(found) >= enough else [])
print(f"{len(found)} companies use Testpilot")
