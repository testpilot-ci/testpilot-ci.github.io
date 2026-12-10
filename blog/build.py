#!/usr/bin/env python3
"""Turns the posts in blog into pages.

    blog/build.py _site https://testpilot.ci

A post is a Markdown file that starts with lines such as title: A title, up
to a line of ---. It needs title, description and date. It can have author,
image, data, code, updated, and draft: true, which DRAFTS=1 shows.
"""
import html
import json
import os
import re
import sys
from datetime import date
from email.utils import format_datetime
from datetime import datetime, timezone
from pathlib import Path

import markdown
from PIL import Image

import art

here = Path(__file__).resolve().parent
out, site = Path(sys.argv[1]), sys.argv[2]
blog = out / "blog"
blog.mkdir(exist_ok=True)
esc = html.escape
about = "How Testpilot works, what CI really costs, and tests that anyone can repeat."


def read(path):
    head, _, body = path.read_text().partition("\n---\n")
    post = dict(line.split(": ", 1) for line in head.splitlines())
    if missing := {"title", "description", "date"} - post.keys():
        sys.exit(f"{path} has no {', '.join(missing)}")
    md = markdown.Markdown(extensions=["extra", "toc", "sane_lists"], extension_configs={"toc": {"toc_depth": "2"}})
    post |= {"name": path.stem, "url": f"{site}/blog/{path.stem}.html", "body": md.convert(body), "toc": md.toc_tokens,
             "minutes": max(1, round(len(re.sub("<svg.*?</svg>|<[^>]*>", "", md.convert(body), flags=re.S).split()) / 220)),
             "day": date.fromisoformat(post["date"])}
    # Code gets a copy button, and wide tables scroll.
    post["body"] = re.sub(r"(<pre>.*?</pre>)", r'<div class="card code">\1<button class="copy" type="button">Copy</button></div>', post["body"], flags=re.S)
    post["body"] = re.sub(r"(<table>.*?</table>)", r'<div class="scroll">\1</div>', post["body"], flags=re.S)
    picture = Image.open(here / post["image"]).convert("RGB") if "image" in post else art.draw(path.stem)
    picture.save(blog / f"{path.stem}.jpg", quality=86, optimize=True)
    post["size"] = picture.size
    art.share(picture, post["title"], out / "assets/brand/testpilot-helmet-right-white.png", here / "fonts/Geist.ttf").save(blog / f"{path.stem}-share.jpg", quality=88, optimize=True)
    return post


def long(d):
    return f"{d:%B} {d.day}, {d.year}"


def page(name, title, description, image, main, data, kind="website", extra=""):
    """Wraps main in the site's own header and footer."""
    shell = (out / "privacy.html").read_text()
    url = f"{site}/blog/{'' if name == 'index' else name + '.html'}"
    facts = json.dumps({"@context": "https://schema.org", "@graph": data}, ensure_ascii=False).replace("</", "<\\/")
    head = f"""<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{url}">
<link rel="alternate" type="application/rss+xml" title="Testpilot blog" href="feed.xml">
<meta property="og:type" content="{kind}">
<meta property="og:site_name" content="Testpilot">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="640">
<meta property="og:image:alt" content="{esc(title)}">
{extra}<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">
{facts}
</script>
"""
    links = shell[shell.index('<meta name="theme-color"'):shell.index("<style>")]
    nav = shell[shell.index("<body>"):shell.index("</nav>") + 6].replace('href="blog/"', 'href="blog/" aria-current="page"').replace("{{LANGUAGES}}", '<span class="push"></span>')
    tail = shell[shell.index("<footer>"):]
    links, nav, tail = (re.sub(r'((?:href|src)=")(?!https?:|/|#|\.\./)', r"\1../", s) for s in (links, nav, tail))
    style = (here / "blog.css").read_text()
    (blog / f"{name}.html").write_text(f'<!DOCTYPE html>\n<html lang="en">\n<head>\n{head}{links}<style>\n{style}</style>\n</head>\n{nav}\n\n{main}\n\n{tail}')


org = {"@type": "Organization", "@id": f"{site}/#org", "name": "Testpilot", "url": f"{site}/", "logo": {"@type": "ImageObject", "url": f"{site}/assets/brand/avatar.png"}}


def trail(*steps):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(steps, 1)]}


posts = [read(p) for p in here.glob("*.md") if os.environ.get("DRAFTS") or "\ndraft: true\n" not in p.read_text().partition("\n---\n")[0] + "\n"]
posts.sort(key=lambda p: (p["day"], p["name"]), reverse=True)

for p in posts:
    author = p.get("author", "Testpilot")
    side = f'<p><small>Date</small><time datetime="{p["date"]}">{long(p["day"])}</time></p>'
    side += f'<p><small>Pilot</small>{esc(author)}</p><p><small>Reading</small>{p["minutes"]} minute{"s" * (p["minutes"] != 1)}</p>'
    for key, label, text in (("data", "Data", "Every result"), ("code", "Run it yourself", "Get the benchmark")):
        if key in p:
            side += f'<p><small>{label}</small><a href="{esc(p[key])}">{text}</a></p>'
    toc = "".join(f'<a href="#{t["id"]}">{t["name"]}</a>' for t in p["toc"])
    w, h = p["size"]
    main = f"""<main class="wrap log">
  <aside>{side}{f'<nav aria-label="Sections">{toc}</nav>' if toc else ""}</aside>
  <article>
    <h1>{esc(p["title"])}</h1>
    <p class="lead">{esc(p["description"])}</p>
    <img class="lede" src="{p["name"]}.jpg" alt="" width="{w}" height="{h}" fetchpriority="high">
{p["body"]}
  </article>
</main>"""
    updated = p.get("updated", p["date"])
    who = {"@id": f"{site}/#org"} if author == "Testpilot" else {"@type": "Person", "name": author}
    data = [org, {"@type": "BlogPosting", "headline": p["title"], "description": p["description"], "image": [f"{site}/blog/{p['name']}-share.jpg", f"{site}/blog/{p['name']}.jpg"],
                  "datePublished": p["date"], "dateModified": updated, "author": who, "publisher": {"@id": f"{site}/#org"}, "mainEntityOfPage": p["url"], "timeRequired": f"PT{p['minutes']}M", "inLanguage": "en"},
            trail(("Blog", f"{site}/blog/"), (p["title"], p["url"]))]
    extra = f'<meta property="article:published_time" content="{p["date"]}">\n<meta property="article:modified_time" content="{updated}">\n<meta name="author" content="{esc(author)}">\n'
    page(p["name"], p["title"], p["description"], f"{site}/blog/{p['name']}-share.jpg", main, data, "article", extra)

lazy = ' loading="lazy"'
cards = "".join(f'<a class="post" href="{p["name"]}.html"><img src="{p["name"]}.jpg" alt="" width="{p["size"][0]}" height="{p["size"][1]}"{lazy if i else ""}><time datetime="{p["date"]}">{long(p["day"])}</time><h2>{esc(p["title"])}</h2><p>{esc(p["description"])}</p></a>\n' for i, p in enumerate(posts))
main = f'<main class="wrap list">\n  <h1>Blog</h1>\n  <div class="posts">\n{cards or "<p>The first post is on its way.</p>"}</div>\n</main>'
data = [org, {"@type": "Blog", "name": "Testpilot blog", "description": about, "url": f"{site}/blog/", "publisher": {"@id": f"{site}/#org"}, "blogPost": [{"@type": "BlogPosting", "headline": p["title"], "url": p["url"], "datePublished": p["date"]} for p in posts]}]
page("index", "Testpilot blog", about, f"{site}/blog/{posts[0]['name']}-share.jpg" if posts else f"{site}/assets/og.png", main, data)

items = "".join(f'<item><title>{esc(p["title"])}</title><link>{p["url"]}</link><guid>{p["url"]}</guid><pubDate>{format_datetime(datetime(p["day"].year, p["day"].month, p["day"].day, tzinfo=timezone.utc))}</pubDate><description>{esc(p["description"])}</description></item>\n' for p in posts)
(blog / "feed.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>Testpilot blog</title><link>{site}/blog/</link><description>{esc(about)}</description><language>en</language><atom:link href="{site}/blog/feed.xml" rel="self" type="application/rss+xml"/>\n{items}</channel></rss>\n')
print(f"{len(posts)} posts")
