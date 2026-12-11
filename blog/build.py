#!/usr/bin/env python3
"""Turns the posts in blog into pages.

    blog/build.py _site https://testpilot.ci

A post is a Markdown file that starts with lines such as title: A title, up
to a line of ---. It needs title, description and date. It can have author,
website and avatar, which are the author's, image, data, code, updated, and
draft: true, which DRAFTS=1 shows. Without an image or avatar, one is drawn.
"""
import html
import json
import os
import re
import shutil
import sys
from datetime import date
from email.utils import format_datetime
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import markdown
from PIL import Image, ImageOps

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
             "minutes": max(1, round(len(re.sub("<(svg|table|pre).*?</\\1>|<[^>]*>", "", md.convert(body), flags=re.S).split()) / 220)),
             "day": date.fromisoformat(post["date"])}
    # Code gets a copy button, and wide tables scroll.
    post["body"] = re.sub(r"(<pre>.*?</pre>)", r'<div class="card code">\1<button class="copy" type="button">Copy</button></div>', post["body"], flags=re.S)
    post["body"] = re.sub(r"(<table>.*?</table>)", r'<div class="scroll">\1</div>', post["body"], flags=re.S)
    picture = Image.open(here / post["image"]).convert("RGB") if "image" in post else art.draw(path.stem)
    picture.save(blog / f"{path.stem}.jpg", quality=86, optimize=True)
    post["size"] = picture.size
    post.setdefault("author", "Testpilot")
    face = Image.open(here / post["avatar"]).convert("RGB") if "avatar" in post else art.draw(post["author"])
    post["face"] = "by-" + re.sub(r"\W+", "-", post["author"].lower()) + ".jpg"
    ImageOps.fit(face, (96, 96)).save(blog / post["face"], quality=88, optimize=True)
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
    nav = shell[shell.index("<body>"):shell.index("</nav>") + 6].replace('href="blog/"', 'href="blog/" aria-current="page"').replace("{{LANGUAGES}}", "")
    tail = shell[shell.index("<footer>"):]
    links, nav, tail = (re.sub(r'((?:href|src)=")(?!https?:|/|#|\.\./)', r"\1../", s) for s in (links, nav, tail))
    style = (here / "blog.css").read_text()
    (blog / f"{name}.html").write_text(f'<!DOCTYPE html>\n<html lang="en">\n<head>\n{head}{links}<style>\n{style}</style>\n</head>\n{nav}\n\n{main}\n\n{tail}')


org = {"@type": "Organization", "@id": f"{site}/#org", "name": "Testpilot", "url": f"{site}/", "logo": {"@type": "ImageObject", "url": f"{site}/assets/brand/avatar.png"}}


def trail(*steps):
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(steps, 1)]}

# Where a post can be shared, with the icon of each place.
places = [
    ("Hacker News", "https://news.ycombinator.com/submitlink?u={url}&t={title}", "M0 24V0h24v24H0zM6.951 5.896l4.112 7.708v5.064h1.583v-4.972l4.148-7.799h-1.749l-2.457 4.875c-.372.745-.688 1.434-.688 1.434s-.297-.708-.651-1.434L8.831 5.896h-1.88z"),
    ("LinkedIn", "https://www.linkedin.com/sharing/share-offsite/?url={url}", "M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"),
    ("X", "https://x.com/intent/post?url={url}&text={title}", "M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z"),
    ("Reddit", "https://www.reddit.com/submit?url={url}&title={title}", "M12 0C5.373 0 0 5.373 0 12c0 3.314 1.343 6.314 3.515 8.485l-2.286 2.286C.775 23.225 1.097 24 1.738 24H12c6.627 0 12-5.373 12-12S18.627 0 12 0Zm4.388 3.199c1.104 0 1.999.895 1.999 1.999 0 1.105-.895 2-1.999 2-.946 0-1.739-.657-1.947-1.539v.002c-1.147.162-2.032 1.15-2.032 2.341v.007c1.776.067 3.4.567 4.686 1.363.473-.363 1.064-.58 1.707-.58 1.547 0 2.802 1.254 2.802 2.802 0 1.117-.655 2.081-1.601 2.531-.088 3.256-3.637 5.876-7.997 5.876-4.361 0-7.905-2.617-7.998-5.87-.954-.447-1.614-1.415-1.614-2.538 0-1.548 1.255-2.802 2.803-2.802.645 0 1.239.218 1.712.585 1.275-.79 2.881-1.291 4.64-1.365v-.01c0-1.663 1.263-3.034 2.88-3.207.188-.911.993-1.595 1.959-1.595Zm-8.085 8.376c-.784 0-1.459.78-1.506 1.797-.047 1.016.64 1.429 1.426 1.429.786 0 1.371-.369 1.418-1.385.047-1.017-.553-1.841-1.338-1.841Zm7.406 0c-.786 0-1.385.824-1.338 1.841.047 1.017.634 1.385 1.418 1.385.785 0 1.473-.413 1.426-1.429-.046-1.017-.721-1.797-1.506-1.797Zm-3.703 4.013c-.974 0-1.907.048-2.77.135-.147.015-.241.168-.183.305.483 1.154 1.622 1.964 2.953 1.964 1.33 0 2.47-.81 2.953-1.964.057-.137-.037-.29-.184-.305-.863-.087-1.795-.135-2.769-.135Z"),
    ("Bluesky", "https://bsky.app/intent/compose?text={title}%20{url}", "M12 10.8c-1.087-2.114-4.046-6.053-6.798-7.995C2.566.944 1.561 1.266.902 1.565.139 1.908 0 3.08 0 3.768c0 .69.378 5.65.624 6.479.815 2.736 3.713 3.66 6.383 3.364.136-.02.275-.039.415-.056-.138.022-.276.04-.415.056-3.912.58-7.387 2.005-2.83 7.078 5.013 5.19 6.87-1.113 7.823-4.308.953 3.195 2.05 9.271 7.733 4.308 4.267-4.308 1.172-6.498-2.74-7.078a8.741 8.741 0 0 1-.415-.056c.14.017.279.036.415.056 2.67.297 5.568-.628 6.383-3.364.246-.828.624-5.79.624-6.478 0-.69-.139-1.861-.902-2.206-.659-.298-1.664-.62-4.3 1.24C16.046 4.748 13.087 8.687 12 10.8Z"),
]


def share(p):
    to = {"url": quote(p["url"], safe=""), "title": quote(p["title"], safe="")}
    links = "".join(f'<a href="{esc(link.format(**to))}" aria-label="Share on {name}" title="{name}"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="{icon}"/></svg></a>' for name, link, icon in places)
    return f'<div class="share"><small>Share</small>{links}<button class="copy" type="button" data-copy="{p["url"]}">Copy link</button></div>'


shutil.copytree(here / "data", blog / "data", dirs_exist_ok=True)
posts = [read(p) for p in here.glob("*.md") if os.environ.get("DRAFTS") or "\ndraft: true\n" not in p.read_text().partition("\n---\n")[0] + "\n"]
posts.sort(key=lambda p: (p["day"], p["name"]), reverse=True)

for p in posts:
    author, name = p["author"], esc(p["author"])
    if "website" in p:
        name = f'<a href="{esc(p["website"])}" rel="author">{name}</a>'
    side = "".join(f'<p><small>{label}</small><a href="{esc(p[key])}">{text}</a></p>' for key, label, text in (("data", "Data", "Every result"), ("code", "Run it yourself", "Get the benchmark")) if key in p)
    toc = "".join(f'<a href="#{t["id"]}">{t["name"]}</a>' for t in p["toc"])
    w, h = p["size"]
    main = f"""<main class="wrap post">
  <header>
    <p class="when"><time datetime="{p["date"]}">{long(p["day"])}</time><span>{p["minutes"]} minute read</span></p>
    <h1>{esc(p["title"])}</h1>
    <p class="lead">{esc(p["description"])}</p>
    <p class="by"><img class="face" src="{p["face"]}" alt="" width="32" height="32">{name}</p>
  </header>
  <img class="lede" src="{p["name"]}.jpg" alt="" width="{w}" height="{h}" fetchpriority="high">
  <div class="log">
  <article>
{p["body"]}
    {share(p)}
  </article>
  <aside>{f'<nav aria-label="Sections"><b>On this page</b>{toc}</nav>' if toc else ""}{side}{share(p)}</aside>
  </div>
</main>"""
    updated = p.get("updated", p["date"])
    who = {"@id": f"{site}/#org"} if author == "Testpilot" else {"@type": "Person", "name": author} | ({"url": p["website"]} if "website" in p else {})
    data = [org, {"@type": "BlogPosting", "headline": p["title"], "description": p["description"], "image": [f"{site}/blog/{p['name']}-share.jpg", f"{site}/blog/{p['name']}.jpg"],
                  "datePublished": p["date"], "dateModified": updated, "author": who, "publisher": {"@id": f"{site}/#org"}, "mainEntityOfPage": p["url"], "timeRequired": f"PT{p['minutes']}M", "inLanguage": "en"},
            trail(("Blog", f"{site}/blog/"), (p["title"], p["url"]))]
    extra = f'<meta property="article:published_time" content="{p["date"]}">\n<meta property="article:modified_time" content="{updated}">\n<meta name="author" content="{esc(author)}">\n'
    page(p["name"], p["title"], p["description"], f"{site}/blog/{p['name']}-share.jpg", main, data, "article", extra)

lazy = ' loading="lazy"'
cards = "".join(f'<a class="item" href="{p["name"]}.html"><img src="{p["name"]}.jpg" alt="" width="{p["size"][0]}" height="{p["size"][1]}"{lazy if i else ""}><div><time datetime="{p["date"]}">{long(p["day"])}</time><h2>{esc(p["title"])}</h2><p>{esc(p["description"])}</p><p class="by"><img class="face" src="{p["face"]}" alt="" width="24" height="24">{esc(p["author"])}</p></div></a>\n' for i, p in enumerate(posts))
main = f'<main class="list">\n  <div class="wrap"><h1>Blog</h1></div>\n{cards or "<p class=wrap>The first post is on its way.</p>"}</main>'
data = [org, {"@type": "Blog", "name": "Testpilot blog", "description": about, "url": f"{site}/blog/", "publisher": {"@id": f"{site}/#org"}, "blogPost": [{"@type": "BlogPosting", "headline": p["title"], "url": p["url"], "datePublished": p["date"]} for p in posts]}]
page("index", "Testpilot blog", about, f"{site}/blog/{posts[0]['name']}-share.jpg" if posts else f"{site}/assets/og.png", main, data)

items = "".join(f'<item><title>{esc(p["title"])}</title><link>{p["url"]}</link><guid>{p["url"]}</guid><pubDate>{format_datetime(datetime(p["day"].year, p["day"].month, p["day"].day, tzinfo=timezone.utc))}</pubDate><description>{esc(p["description"])}</description></item>\n' for p in posts)
(blog / "feed.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>Testpilot blog</title><link>{site}/blog/</link><description>{esc(about)}</description><language>en</language><atom:link href="{site}/blog/feed.xml" rel="self" type="application/rss+xml"/>\n{items}</channel></rss>\n')
print(f"{len(posts)} posts")
