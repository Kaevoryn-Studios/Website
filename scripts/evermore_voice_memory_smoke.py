from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
page = (ROOT / "evermore-voice-memory.html").read_text(encoding="utf-8")
home = (ROOT / "evermore.html").read_text(encoding="utf-8")
sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")

checks = {
    "Evermore homepage links to voice memory preservation": 'href="evermore-voice-memory.html"' in home,
    "voice memory page is in sitemap": "/evermore-voice-memory.html</loc>" in sitemap,
    "original recording preview is explicitly local-only": "Not uploaded or saved." in page and "URL.createObjectURL(file)" in page,
    "page revokes temporary preview URL": "URL.revokeObjectURL" in page,
    "no upload form or network submission exists": "<form" not in page and "fetch(" not in page and "XMLHttpRequest" not in page,
    "secure intake is clearly closed": "Private audio archive intake is not open yet." in page,
    "3-minute minimum and 10–15-minute recommendation are stated": "3 minutes" in page and "10–15 minutes" in page,
    "AI recreation is separate from original preservation": "must never automatically create a voice model" in page,
    "neutral narrator explains AI disclosure": "neutral narrator voice" in page and "computer-created representation" in page,
    "separate consent and authority safeguards are explained": "specific permission" in page and "appropriate legal authority" in page,
    "acknowledgement is not legal consent": "not saved as legal consent" in page,
    "memory vault and permission center links exist": 'href="evermore-vault.html"' in page and 'href="evermore-permission-center.html"' in page,
}
for label, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + label)
if not all(checks.values()):
    raise SystemExit(1)
print(f"All {len(checks)} voice memory preservation checks passed.")
