#!/usr/bin/env python3
"""Regression checks for Infinity Vision AI accessibility and sitemap discovery."""
from html.parser import HTMLParser
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "infinity-ai.html"
SITEMAP = ROOT / "sitemap.xml"

class Probe(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

source = PAGE.read_text(encoding="utf-8")
probe = Probe()
probe.feed(source)

def require(condition, message):
    if not condition:
        raise SystemExit(f"FAIL: {message}")
    print(f"PASS: {message}")

require(any(tag == "a" and attrs.get("class") == "skip-link" and attrs.get("href") == "#main-content" for tag, attrs in probe.tags),
        "Infinity Vision AI has a skip link targeting main content")
require(any(tag == "main" and attrs.get("id") == "main-content" for tag, attrs in probe.tags),
        "skip-link target exists on the main landmark")
require(any(tag == "nav" and attrs.get("aria-label") == "Primary navigation" for tag, attrs in probe.tags),
        "primary navigation has an accessible name")
require(any(tag == "div" and attrs.get("class") == "stars" and attrs.get("aria-hidden") == "true" for tag, attrs in probe.tags),
        "decorative starfield is hidden from assistive technology")
require(".skip-link:focus" in source and "a:focus-visible" in source,
        "keyboard focus indicators are present")
require("@media (prefers-reduced-motion: reduce)" in source and "animation: none !important" in source,
        "core animation respects reduced-motion preferences")

root = ET.parse(SITEMAP).getroot()
ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
locations = [node.text.strip() for node in root.findall("sm:url/sm:loc", ns) if node.text and node.text.strip()]
target = "https://kaevoryn-studios.github.io/Website/infinity-ai.html"
require(target in locations, "Infinity Vision AI standalone page is listed in sitemap")
require(len(locations) == len(set(locations)), "sitemap URLs are unique")
print("Infinity Vision AI accessibility and sitemap checks completed.")
