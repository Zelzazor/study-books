#!/usr/bin/env python3
"""Rebuild the root index.html from every <folder>/index.html in this repository.

Usage: python3 scripts/build_index.py
The link text comes from each page's <title>. An optional one-line description
is read from <folder>/description.txt.
"""
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent


class TitleParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_title = False
        self.done = False
        self.title = ""

    def handle_starttag(self, tag, attrs):
        if tag == "title" and not self.done:
            self.in_title = True

    def handle_endtag(self, tag):
        if tag == "title" and self.in_title:
            self.in_title = False
            self.done = True

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def read_title(page):
    parser = TitleParser()
    parser.feed(page.read_text(encoding="utf-8"))
    return parser.title.strip() or page.parent.name


def courses():
    for page in ROOT.glob("*/index.html"):
        if page.parent.name.startswith("."):
            continue
        note = page.parent / "description.txt"
        description = note.read_text(encoding="utf-8").strip() if note.exists() else ""
        yield read_title(page), page.parent.name, description


def main():
    found = sorted(courses(), key=lambda c: c[0].casefold())
    items = "\n".join(
        f'    <li><a href="{quote(folder)}/"><strong>{escape(title)}</strong>{escape(desc)}</a></li>'
        for title, folder, desc in found
    )
    target = ROOT / "index.html"
    html = target.read_text(encoding="utf-8")
    start, end = "<ul>\n", "\n  </ul>"
    head, rest = html.split(start, 1)
    _, tail = rest.split(end, 1)
    target.write_text(head + start + items + end + tail, encoding="utf-8")
    print(f"index.html updated with {len(found)} course(s)")


if __name__ == "__main__":
    main()
