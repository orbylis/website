#!/usr/bin/env python3
"""Build the Orbylis Desktop website into _site/.

Pages live in src/pages/ as .md or .html files with YAML front matter:

    ---
    title: Page title | Orbylis Desktop
    description: One sentence.
    layout: page          # page (default for .md), raw (default for .html)
    ---

`foo.md` becomes /foo/, `foo/index.md` becomes /foo/ too, `index.md` is the
home page. Jinja2 runs over every page body, so pages can use {{ data.* }}.
Static files (assets/, CNAME, downloads.json, favicon.svg) are copied as is.
"""
import hashlib
import html as html_lib
import json
import os
import re
import shutil
import sys
from pathlib import Path

import jinja2
import markdown
import yaml
from PIL import Image

import catalog
import packages

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUT = ROOT / "_site"
STATIC = ["assets", "CNAME", "downloads.json", "favicon.svg"]
TAGS = re.compile(r"<(script|style)\b.*?</\1>|<[^>]+>", re.S)
FM = re.compile(r"\A---\n(.*?)\n---\n", re.S)
DOCS = "https://docs.orbylis.org"


def shot_info(name):
    """Which files assets/shots/ has for a screenshot, and its 2x size; None when there are none."""
    found = {}
    for theme in ("light", "dark"):
        files = [ROOT / "assets" / "shots" / f"{name}-{theme}-{scale}.webp" for scale in ("1x", "2x")]
        if all(f.is_file() for f in files):
            with Image.open(files[1]) as image:
                found[theme] = image.size
    if not found:
        return None
    width, height = found.get("light") or found["dark"]
    return {"themes": sorted(found), "w": width // 2, "h": height // 2}


def load_data():
    d = {p.stem: json.loads(p.read_text()) for p in sorted((SRC / "data").glob("*.json"))}
    h = hashlib.md5()
    for f in ("site.css", "apps-filter.js", "catalog.js", "open-in-software.js", "get.js", "packages.js"):
        h.update((ROOT / "assets" / f).read_bytes())
    d["v"] = h.hexdigest()[:8]
    d["origin"] = "https://orbylis.org"
    d["downloads"] = None  # no downloads.json until a release is published
    if (ROOT / "downloads.json").exists():
        d["downloads"] = json.loads((ROOT / "downloads.json").read_text())
    # Release branches and their end of life, fetched from orbylis/.github by the workflow
    support = ROOT / ".cache" / "releases.json"
    d["support"] = json.loads(support.read_text())["releases"] if support.exists() else []
    return d


def split(text):
    m = FM.match(text)
    if not m:
        return {}, text
    return yaml.safe_load(m.group(1)) or {}, text[m.end():]


def url_for(rel: Path) -> str:
    parts = list(rel.with_suffix("").parts)
    if parts[-1] == "index":
        parts.pop()
    return "/" + "/".join(parts) + ("/" if parts else "")


def redirect_stub(out_dir, url, target, origin):
    """A page that only sends the reader on, for an address that moved. It keeps the part after #."""
    absolute = target if "://" in target else origin + target
    dest = out_dir / url.lstrip("/") / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
                    f'<title>Moved from {url} | Orbylis Desktop</title>'
                    f'<meta name="description" content="This page moved to {target}.">'
                    f'<script>location.replace({json.dumps(target)} + location.hash)</script>'
                    f'<noscript><meta http-equiv="refresh" content="0; url={target}"></noscript>'
                    f'<link rel="canonical" href="{absolute}"></head>'
                    f'<body><h1>This page has moved</h1><p><a href="{target}">Continue</a></p></body></html>\n')


def app_icon(app_id):
    """The app's own icon in assets/icons/, or the Orbylis mark when there is none."""
    for ext in ("svg", "png"):
        if (ROOT / "assets" / "icons" / f"{app_id}.{ext}").is_file():
            return f"/assets/icons/{app_id}.{ext}"
    return "/assets/logo.svg"


def get_pages(env, data, listed, out):
    """/get/<app id>/ for every app in the catalog. Returns their URLs."""
    urls = []
    for app in listed:
        url = f"/get/{app['id']}/"
        page = {"url": url, "title": f"Get {app['name']} ({app['id']}) | Orbylis Desktop",
                "description": html_lib.escape(f"Install {html_lib.unescape(app['name'])} from Software on Orbylis Desktop."[:150]),
                "h1": "", "lead": "", "pill": "", "back": False, "section": ""}
        dest = out / url.lstrip("/") / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(env.get_template("get.html").render(page=page, nav=data["nav"], data=data, app=app))
        urls.append(url)
    return urls


def main():
    data = load_data()
    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(SRC / "templates"),
        autoescape=False, keep_trailing_newline=True,
        undefined=jinja2.StrictUndefined,
    )
    env.globals["shot_info"] = shot_info
    env.globals["app_icon"] = app_icon
    # PREVIEW=1 marks the screenshots still to be taken. A published build leaves them out.
    env.globals["preview"] = bool(os.environ.get("PREVIEW"))
    md = markdown.Markdown(extensions=["extra", "toc", "sane_lists", "codehilite"],
                           extension_configs={"codehilite": {"guess_lang": False, "css_class": "highlight"}})
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    for name in STATIC:
        s = ROOT / name
        if s.is_dir():
            shutil.copytree(s, OUT / name)
        elif s.exists():
            shutil.copy2(s, OUT / name)

    try:
        data["packages"] = packages.load()
    except Exception as error:
        if not os.environ.get("FIRST_RELEASE_PENDING"):
            raise
        print(f"packages: no OS image ({type(error).__name__})")
        data["packages"] = None

    count = 0
    entries = []
    for f in sorted((SRC / "pages").rglob("*")):
        if f.suffix not in (".md", ".html"):
            continue
        rel = f.relative_to(SRC / "pages")
        meta, body = split(f.read_text())
        url = url_for(rel)
        if meta.get("redirect"):
            redirect_stub(out_dir=OUT, url=url, target=meta["redirect"], origin=data["origin"])
            continue
        page = {"url": url, "title": "", "description": "", "h1": "", "lead": "", "pill": "", "back": False, "section": "", **meta}
        ctx = {"page": page, "nav": data["nav"], "data": data}
        body = env.from_string(body).render(**ctx)
        if f.suffix == ".md":
            md.reset()
            body = md.convert(body)
            layout = meta.get("layout", "page")
        else:
            layout = meta.get("layout", "raw")
        if layout == "packages" and not data["packages"]:
            layout = "page"
            body += "<p>The package list is coming with the first release.</p>"
        html = env.get_template(f"{layout}.html").render(content=body, **ctx)
        if url == "/404/":
            dest = OUT / "404.html"
        else:
            dest = OUT / url.lstrip("/") / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(html)
        count += 1
        if url not in ("/404/", "/download/"):
            entries.append((url, page["title"], page["description"], body))
    # One page per app, from src/templates/app.html and src/data/apps.json.
    apps = data["apps"]
    by_id = {a["id"]: a for a in apps}
    for app in apps:
        url = f"/apps/{app['id']}/"
        page = {"url": url, "title": f"{app['name']} | Orbylis Desktop", "description": html_lib.escape(app["pitch"]),
                "h1": "", "lead": "", "pill": "", "back": False, "section": ""}
        ctx = {"page": page, "nav": data["nav"], "data": data, "app": app, "by_id": by_id}
        dest = OUT / "apps" / app["id"] / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        html = env.get_template("app.html").render(**ctx)
        dest.write_text(html)
        count += 1
        entries.append((url, page["title"], page["description"], html.split("<main", 1)[1].split("</main>", 1)[0]))
    # The App Catalog, generated from the Flatpak index.
    try:
        listed = catalog.load(OUT)
    except Exception as error:
        # Until the first release (FIRST_RELEASE_PENDING in pages.yml). Without it, a failure stops the
        # build, so the site that is up keeps its catalog.
        if not os.environ.get("FIRST_RELEASE_PENDING"):
            raise
        print(f"catalog: no app index ({type(error).__name__})")
        listed = []
    names = [a["name"] for a in listed]
    blank = {"h1": "", "lead": "", "pill": "", "back": False, "section": ""}
    page = {**blank, "url": "/apps/catalog/", "title": "App Catalog | Orbylis Desktop",
            "description": "Every app in the Orbylis Apps source, with what each one can access."}
    if listed:
        html = env.get_template("catalog.html").render(page=page, nav=data["nav"], data=data, apps=listed,
                                                       categories=sorted({a["category"] for a in listed}, key=lambda c: (c == "Other", c)))
    else:
        html = env.get_template("page.html").render(page={**page, "h1": "App Catalog"}, nav=data["nav"], data=data,
                                                    content="<p>The App Catalog is coming soon.</p>")
    (OUT / "apps" / "catalog").mkdir(parents=True, exist_ok=True)
    (OUT / "apps" / "catalog" / "index.html").write_text(html)
    entries.append((page["url"], page["title"], page["description"], page["description"]))
    extra_urls = []
    for app in listed:
        url = f"/apps/catalog/{app['id']}/"
        name = app["name"] if names.count(app["name"]) == 1 else f"{app['name']} ({app['id']})"
        summary = html_lib.unescape(app["summary"]) or f"{html_lib.unescape(app['name'])} for Orbylis Desktop."
        page = {**blank, "url": url, "title": f"{name} in the App Catalog | Orbylis Desktop",
                "description": html_lib.escape(summary[:150])}
        dest = OUT / url.lstrip("/") / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(env.get_template("catalog_app.html").render(page=page, nav=data["nav"], data=data, app=app))
        extra_urls.append(url)
    count += 1 + len(listed) + len(get_pages(env, data, listed, OUT))

    if not listed:  # links to single apps go to the catalog page
        for f in OUT.rglob("*.html"):
            t = f.read_text()
            new = re.sub(r'href="/apps/catalog/[^"#?]+/"', 'href="/apps/catalog/"', t)
            if new != t:
                f.write_text(new)

    # sitemap, robots, search index
    origin = data["origin"]
    urls = sorted([u for u, *_ in entries] + extra_urls) + ["/download/"]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{origin}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {origin}/sitemap.xml\n")
    # Developer documentation moved to docs.orbylis.org. Tools that still ask for the old files are told where.
    (OUT / "developers" / "hig.md").write_text(f"# Moved\n\nThe guidelines are now at {DOCS}/hig.md\n")
    (OUT / "llms.txt").write_text(
        "# Orbylis Desktop\n\n> A Linux desktop. Apps for it are GTK 4 and Granite 9 Flatpaks.\n\n"
        "## App development\n\n"
        f"- [Developer documentation]({DOCS}/llms.txt): guidelines, guides and API reference\n")
    index = []
    for u, title, desc, body in entries:
        text = re.sub(r"\s+", " ", html_lib.unescape(TAGS.sub(" ", body))).strip()
        index.append({"u": u, "t": title.split(" | ")[0], "d": desc, "x": text[:4000]})
    (OUT / "search-index.json").write_text(json.dumps(index, separators=(",", ":"), ensure_ascii=False))
    print(f"built {count} pages into {OUT}")


if __name__ == "__main__":
    sys.exit(main())
