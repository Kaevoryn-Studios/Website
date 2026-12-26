#!/usr/bin/env python3
"""Static accessibility regression checks for the public EVERMORE journey."""
from html.parser import HTMLParser
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = (
    "404.html",
    "evermore.html",
    "evermore-timeless.html",
    "evermore-family-home.html",
    "evermore-family-story-studio.html",
    "evermore-family-albums.html",
    "evermore-vault.html",
    "evermore-permission-center.html",
    "evermore-human-review-console.html",
    "evermore-evidence-ledger.html",
    "evermore-family-review.html",
    "evermore-family-story-review.html",
    "evermore-memory-garden.html",
    "evermore-walkable-garden.html",
    "evermore-family-time-capsules.html",
    "evermore-legacy-handoff.html",
    "evermore-legacy-controls.html",
    "evermore-handoff-readiness.html",
    "evermore-launch-readiness.html",
)

class Probe(HTMLParser):
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.targets = set()
        self.lang = False
        self.title = False
        self.viewport = False
        self.main = False
        self.nav = False
        self.skip_targets = []
        self.images_missing_alt = 0
        self.controls = []
        self.labels_for = set()
        self.label_stack = []
        self.wrapped_controls = set()
        self.links = []
        self.buttons = []
        self._text_stack = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.append(a["id"])
            self.targets.add(a["id"])
        if tag == "html":
            self.lang = bool(a.get("lang"))
        if tag == "title":
            self.title = True
        if tag == "meta" and a.get("name", "").lower() == "viewport":
            self.viewport = True
        if tag == "main":
            self.main = True
        if tag == "nav":
            self.nav = True
        if tag == "label":
            if a.get("for"):
                self.labels_for.add(a["for"])
            self.label_stack.append([])
        if tag in ("input", "select", "textarea"):
            typ = a.get("type", "").lower()
            if not (tag == "input" and typ == "hidden"):
                control = {"id": a.get("id"), "aria": a.get("aria-label"),
                           "labelledby": a.get("aria-labelledby"), "tag": tag}
                self.controls.append(control)
                if self.label_stack:
                    self.label_stack[-1].append(control)
        if tag == "img" and "alt" not in a:
            self.images_missing_alt += 1
        if tag == "a":
            self._text_stack.append({"tag": "a", "text": "", "aria": a.get("aria-label"),
                                     "href": a.get("href"), "classes": a.get("class", "")})
            if {"skip", "skip-link"} & set(a.get("class", "").split()):
                self.skip_targets.append(a.get("href", ""))
        if tag == "button":
            self._text_stack.append({"tag": "button", "text": "", "aria": a.get("aria-label")})
        if tag not in self.VOID:
            self.targets.add(f"__open_{tag}_{len(self.targets)}")

    def handle_endtag(self, tag):
        if tag == "label" and self.label_stack:
            controls = self.label_stack.pop()
            self.wrapped_controls.update(id(control) for control in controls)
        if tag in ("a", "button"):
            for i in range(len(self._text_stack) - 1, -1, -1):
                if self._text_stack[i]["tag"] == tag:
                    item = self._text_stack.pop(i)
                    self.links.append(item) if tag == "a" else self.buttons.append(item)
                    break

    def handle_data(self, data):
        for item in self._text_stack:
            item["text"] += data

def require(ok, message):
    if not ok:
        raise SystemExit("FAIL: " + message)
    print("PASS: " + message)

for filename in PAGES:
    path = ROOT / filename
    require(path.is_file(), f"{filename} exists")
    source = path.read_text(encoding="utf-8")
    probe = Probe()
    probe.feed(source)
    require(probe.lang, f"{filename}: document language is declared")
    require(probe.title, f"{filename}: browser title exists")
    require(probe.viewport, f"{filename}: responsive viewport is declared")
    require(probe.main and probe.nav, f"{filename}: main content and navigation landmarks exist")
    require(len(re.findall(r"<h1\\b", source, re.I)) >= 1, f"{filename}: page has a primary heading")
    require(not probe.images_missing_alt, f"{filename}: every image has an alt attribute")
    duplicates = sorted({item for item in probe.ids if probe.ids.count(item) > 1})
    require(not duplicates, f"{filename}: IDs are unique" + (f" ({duplicates})" if duplicates else ""))
    require(any(target and target.startswith("#") and target[1:] in probe.ids
                for target in probe.skip_targets), f"{filename}: skip link points to an existing target")
    for control in probe.controls:
        named = bool(control["aria"] or control["labelledby"] or
                     (control["id"] and control["id"] in probe.labels_for) or
                     id(control) in probe.wrapped_controls)
        require(named, f"{filename}: {control['tag']} control has an accessible label")
    for link in probe.links:
        require(bool(link["aria"] or link["text"].strip()),
                f"{filename}: link has an accessible name")
    for button in probe.buttons:
        require(bool(button["aria"] or button["text"].strip()),
                f"{filename}: button has an accessible name")

css = (ROOT / "site.css").read_text(encoding="utf-8")
require("prefers-reduced-motion" in css, "shared stylesheet respects reduced-motion preferences")
require(":focus-visible" in css, "shared stylesheet provides visible keyboard focus")
print("EVERMORE accessibility regression checks completed.")
