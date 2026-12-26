from pathlib import Path

page = Path("evermore-timeless.html").read_text()
landing = Path("evermore.html").read_text()
checks = {
    "TIMELESS page exists": "EVERMORE TIMELESS" in page and "Generations United" in page,
    "ancestor profile workbench": 'id="ancestor-form"' in page and "CREATE LOCAL PROFILE PREVIEW" in page,
    "evidence provenance ledger": 'id="evidence-form"' in page and "Documented / directly sourced" in page,
    "source-grounded Q&A demo": 'id="ask"' in page and "do not answer" not in page.lower(),
    "no media upload input": 'type="file"' not in page.lower(),
    "no fake resurrection claim": "not the person" in page and "No demonstrated technology" in page,
    "privacy and authorization gate": "authorization review" in page and "withdrawal" in page,
    "landing page links TIMELESS": 'href="evermore-timeless.html"' in landing,
    "no voice clone or media upload code": "getUserMedia" not in page and "mediaDevices" not in page,
}
for label, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + label)
if not all(checks.values()):
    raise SystemExit(1)
