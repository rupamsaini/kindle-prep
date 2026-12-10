"""Compile the Markdown manifest into EPUB books and static OPDS feeds."""
import os
import re
import shutil
import tempfile
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

import markdown
import requests
import yaml
from ebooklib import epub

ROOT = Path(__file__).resolve().parent
ATOM = "http://www.w3.org/2005/Atom"
NAV = "application/atom+xml;profile=opds-catalog;kind=navigation"
ACQ = NAV.replace("navigation", "acquisition")
DOWNLOAD = "http://opds-spec.org/acquisition"
CSS = b"""
body { font-family: serif; line-height: 1.5; }
h1, h2, h3, h4, h5, h6 { page-break-after: avoid; }
pre { font-family: monospace; white-space: pre-wrap; font-size: 0.85em;
      border-left: 2px solid #000; padding-left: 0.5em; }
code { font-family: monospace; }
.page-break { page-break-before: always; break-before: page; }
"""


def read_source(source):
    if set(source) == {"local"}:
        return (ROOT / source["local"]).read_text(encoding="utf-8")
    if set(source) == {"url"}:
        response = requests.get(source["url"], timeout=30)
        response.raise_for_status()
        return response.content.decode("utf-8-sig")
    raise ValueError(f"Expected exactly one local path or URL: {source}")


def write_book(path, sources, title, identifier):
    book = epub.EpubBook()
    book.set_identifier(identifier)
    book.set_title(title)
    book.set_language("en")
    book.add_author("Kindle Interview Prep")
    style = epub.EpubItem(uid="style", file_name="reader.css",
                         media_type="text/css", content=CSS)
    book.add_item(style)
    chapters = []
    for i, source in enumerate(sources, 1):
        raw = read_source(source)
        heading = re.search(r"^#\s+(.+)$", raw, re.MULTILINE)
        chapter = epub.EpubHtml(title=heading[1] if heading else f"Chapter {i}",
                               file_name=f"chapter-{i}.xhtml", lang="en")
        html = markdown.markdown(raw, extensions=["fenced_code", "tables"],
                                 output_format="xhtml")
        chapter.content = html.replace("<!-- pagebreak -->", '<div class="page-break"></div>')
        chapter.add_item(style)
        book.add_item(chapter)
        chapters.append(chapter)
    book.toc = chapters
    book.spine = ["nav", *chapters]
    book.add_item(epub.EpubNav())
    book.add_item(epub.EpubNcx())
    epub.write_epub(str(path), book, {"raise_exceptions": True})


def metadata(node, identifier, title, updated):
    for name, value in (("id", identifier), ("title", title), ("updated", updated)):
        ET.SubElement(node, name).text = value


def feed(url, title, updated, kind):
    root = ET.Element("feed", xmlns=ATOM)
    metadata(root, url, title, updated)
    ET.SubElement(ET.SubElement(root, "author"), "name").text = "Kindle Interview Prep"
    ET.SubElement(root, "link", href=url, rel="self", type=kind)
    return root


def entry(parent, url, title, updated, kind, rel, summary):
    node = ET.SubElement(parent, "entry")
    metadata(node, url, title, updated)
    ET.SubElement(node, "summary").text = summary
    ET.SubElement(node, "link", href=url, type=kind, rel=rel)


def generate(config, out):
    base = os.environ.get("CATALOG_BASE_URL", config["base_url"]).rstrip("/")
    parsed = urlsplit(base)
    if parsed.scheme not in ("https", "http") or not parsed.netloc or parsed.query or parsed.fragment:
        raise ValueError("base_url must be an absolute HTTP(S) site URL")
    books = out / "books"
    feeds = out / "opds"
    books.mkdir()
    feeds.mkdir()
    updated = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    catalog = {}

    def new_feed(stem, title, kind):
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", stem) or stem in catalog:
            raise ValueError(f"Invalid or conflicting feed name: {stem}")
        url = f"{base}/opds/{stem}.xml"
        catalog[stem] = feed(url, title, updated, kind)
        return catalog[stem], url

    index, _ = new_feed("index", config["catalog_title"], NAV)
    for track in config["tracks"]:
        track_feed, url = new_feed(track["id"], track["title"], NAV)
        entry(index, url, track["title"], updated, NAV, "subsection", track["summary"])
        for topic in track["topics"]:
            stem = f"{track['id']}-{topic['id']}"
            topic_feed, url = new_feed(stem, topic["title"], ACQ)
            entry(track_feed, url, topic["title"], updated, ACQ, "subsection", topic["summary"])
            for key, label in (("study", "Study Pack"), ("questions", "Question Pack")):
                if topic[key]:
                    filename = f"{stem}-{key}.epub"
                    url = f"{base}/books/{filename}"
                    title = f"{topic['title']} — {label}"
                    write_book(books / filename, topic[key], title, url)
                    entry(topic_feed, url, title, updated, "application/epub+zip",
                          DOWNLOAD, topic["summary"])
    for stem, root in catalog.items():
        ET.indent(root)
        ET.ElementTree(root).write(feeds / f"{stem}.xml", encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    config = yaml.safe_load((ROOT / "sources.yaml").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        generate(config, Path(tmp))
        dist = ROOT / "dist"
        dist.mkdir(exist_ok=True)
        for name in ("books", "opds"):
            target = dist / name
            if target.exists():
                shutil.rmtree(target)
            (Path(tmp) / name).rename(target)
