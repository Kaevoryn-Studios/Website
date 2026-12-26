from pathlib import Path

page = Path("evermore-timeless.html").read_text()
landing = Path("evermore.html").read_text()
checks = {
    "TIMELESS page exists": "EVERMORE TIMELESS" in page and "Generations United" in page,
    "ancestor profile workbench": 'id="ancestor-form"' in page and "CREATE LOCAL PROFILE PREVIEW" in page,
    "evidence provenance ledger": 'id="evidence-form"' in page and "Documented / directly sourced" in page,
    "secure intake planning": 'id="secure-intake"' in page and 'id="intake-check"' in page,
    "separate permission scope": 'id="permissions"' in page and 'id="permission-check"' in page,
    "likeness evidence assessment": 'id="likeness"' in page and 'id="likeness-check"' in page,
    "source-grounded conversation": 'id="conversation-ask"' in page and "not invent a memory" in page,
    "immersive scene planner": 'id="immersive"' in page and 'id="vr-scene"' in page,
    "research lab": 'id="research"' in page and "Cloning" in page and "Consciousness" in page,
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
