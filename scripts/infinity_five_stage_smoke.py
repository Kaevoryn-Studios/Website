#!/usr/bin/env python3
"""Static release checks for the Infinity five-stage park experience."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
def read(name):
    return (ROOT / name).read_text(encoding="utf-8")
explorer, companion, underground = (read(n) for n in ("infinity-park-explorer.html", "infinity-companion.html", "infinity-underground.html"))
index, parks = read("index.html"), read("parks.html")
checks = {
    "four destinations available": all(f'value="{p}"' in explorer for p in ("kingdoms", "beyond", "afterdark", "wilds")),
    "keyboard and touch movement": all(x in explorer for x in ("data-dir", "keydown", "pointermove")),
    "WebXR controller navigation": all(x in explorer for x in ("inputSources", "gamepad", "immersive-vr")),
    "landmark discovery avoids coordinate mutation": "l.x+=9999" not in explorer and "lastDiscovered" in explorer,
    "companion uses all four park names": all(x in companion for x in ("Kaevoryn Kingdoms", "Kaevoryn Beyond", "Kaevoryn Afterdark", "Kaevoryn Wilds")),
    "companion links to explorer": 'href="infinity-park-explorer.html"' in companion,
    "companion checklist count is accurate": "0 of 10 planned" in companion and "checks.length" in companion,
    "companion itinerary export and import": all(x in companion for x in ("exportPlan", "importPlan", "downloadPlan", "importPlan(file)", "application/json")),
    "companion print itinerary action": 'id="printPlan"' in companion and "window.print()" in companion,
    "underground is clearly conceptual": "not a real or currently walkable underground tunnel system" in underground,
    "underground has all stations": all(x in underground for x in ("KINGDOMS STATION", "BEYOND STATION", "AFTERDARK STATION", "WILDS STATION", "INFINITY OPERATIONS HUB")),
    "homepage links to explorer": "infinity-park-explorer.html" in index,
    "parks hub links to explorer": "infinity-park-explorer.html" in parks,
}
for name, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + name)
failed = [name for name, ok in checks.items() if not ok]
if failed:
    raise SystemExit(f"{len(failed)} Infinity release check(s) failed")
print(f"All {len(checks)} Infinity five-stage checks passed.")
