#!/usr/bin/env python3
"""Regression checks for Kaevoryn's branded GitHub Pages 404 recovery page."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "404.html"

class PageProbe(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.links = []
        self.tags = []
        self.text = []
        self.title = False
        self.description = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        href = attrs.get("href", "")
        if href and not href.startswith(("http://", "https://", "mailto:", "tel:", "javascript:")):
            self.links.append(href)
        if tag == "meta" and attrs.get("name") == "description" and attrs.get("content"):
            self.description = True
        if tag == "title":
            self.title = True

    def handle_data(self, data):
        self.text.append(data)

def require(condition, message):
    if not condition:
        raise SystemExit(f"FAIL: {message}")
    print(f"PASS: {message}")

require(PAGE.is_file(), "branded 404 page exists")
source = PAGE.read_text(encoding="utf-8")
probe = PageProbe()
probe.feed(source)
body = " ".join(probe.text)
require(probe.title and "Signal Lost" in source, "404 page has a descriptive browser title")
require(probe.description, "404 page has a search/social description")
require('lang="en"' in source and 'name="viewport"' in source, "404 page declares language and responsive viewport")
require('class="skip-link"' in source and 'aria-label="Primary navigation"' in source, "404 page has accessible skip link and navigation")
require("This world isn't here." in body, "404 page clearly explains the missing destination")
require("Choose your next destination." in body, "404 page offers a recovery action")
for href in ("index.html", "projects.html", "invitation.html", "contact.html"):
    require(href in probe.links, f"404 recovery page links to {href}")
for href in probe.links:
    target = (PAGE.parent / urlsplit(href).path).resolve()
    require(target.exists(), f"404 local destination resolves: {href}")
require("prefers-reduced-motion" not in source or "site.css" in source, "404 uses shared site styling and its reduced-motion rules")
require("<script" not in source.lower(), "404 recovery page has no unnecessary executable script")
print("404 recovery checks completed.")
