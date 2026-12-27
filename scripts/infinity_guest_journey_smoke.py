from pathlib import Path
from contextlib import contextmanager
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

class QuietHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)
    def log_message(self, *_args):
        pass

@contextmanager
def local_site():
    server = ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}/"
    finally:
        server.shutdown()
        thread.join(timeout=2)
        server.server_close()

def open_page(page, url, filename):
    page.goto(url + filename, wait_until="load")
    page.wait_for_timeout(100)

def require(condition, message):
    if not condition:
        raise SystemExit("FAIL: " + message)
    print("PASS: " + message)

def main():
    with local_site() as url, sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 390, "height": 844})

        # Guest Experience Center: park filters and day-outline builder.
        open_page(page, url, "guest-experience.html")
        page.locator('[data-filter="kingdoms"]').click()
        require(page.locator('[data-filter="kingdoms"]').get_attribute("aria-pressed") == "true",
                "guest park filter exposes its selected state")
        require(page.locator('[data-park="kingdoms"]:visible').count() > 0 and
                page.locator('[data-park="beyond"]:visible').count() == 0,
                "guest park filter shows only the selected destination")
        page.locator(".plan-choice").first.check()
        page.locator("#makePlan").click()
        require("Explore an attraction" in page.locator("#planOutput").inner_text(),
                "guest day outline reflects the selected activity")

        # Welcome desk: searchable directory and guided resource routing.
        open_page(page, url, "guest-services.html")
        page.locator("#directorySearch").fill("maps")
        require("matching resource" in page.locator("#searchCount").inner_text().lower(),
                "guest services directory filters matching resources")
        page.locator("#clearSearch").click()
        require("showing all" in page.locator("#searchCount").inner_text().lower(),
                "guest services directory restores all resources")
        page.locator("#helpTopic").select_option("maps")
        page.locator("#helpForm button[type=submit]").click()
        require(page.locator("#helpResult a").get_attribute("href") == "interactive-maps.html",
                "guided guest help recommends the interactive map")

        # Interactive park map: selecting a place adds it to a local day plan.
        open_page(page, url, "infinity-interactive-park-map.html")
        page.locator('.park[data-park="kingdoms"]').click()
        page.locator("#places [data-select]").first.click()
        selected_name = page.locator("#detailName").inner_text()
        page.locator("#addStop").click()
        saved = page.evaluate("JSON.parse(localStorage.getItem('kaevorynInfinityJourney') || 'null')")
        require(saved and len(saved.get("stops", [])) == 1 and
                saved["stops"][0]["name"] == selected_name,
                "map selection is saved as a park-day stop")
        page.locator("#addStop").click()
        require("already" in page.locator("#status").inner_text().lower(),
                "map prevents adding the same stop twice")

        # Companion: local checklist saves, restores and clears without losing plan details.
        open_page(page, url, "infinity-companion.html")
        page.locator("#parkChoice").select_option(label="Kaevoryn Wilds")
        page.locator("#planName").fill("Family adventure")
        page.locator("#checklist input").first.check()
        page.locator("#savePlan").click()
        companion = page.evaluate("JSON.parse(localStorage.getItem('kaevoryn.infinityCompanion.plan.v1') || 'null')")
        require(companion and companion["name"] == "Family adventure" and
                "Explore the park map" in companion["tasks"],
                "companion saves the selected park-day checklist locally")
        page.reload()
        require(page.locator("#saveStatus").inner_text().lower().find("restored") >= 0,
                "companion restores the saved checklist")
        page.locator("#clearPlan").click()
        cleared = page.evaluate("JSON.parse(localStorage.getItem('kaevoryn.infinityCompanion.plan.v1') || 'null')")
        require(cleared and cleared["name"] == "Family adventure" and not cleared["tasks"],
                "clearing checklist preserves the plan name and destination")

        # Comfort Center: private local preferences and rest-stop planning.
        open_page(page, url, "infinity-accessibility-center.html")
        page.locator("#pace").select_option(label="Balanced day")
        page.locator("#save").click()
        profile = page.evaluate("JSON.parse(localStorage.getItem('kaevorynInfinityComfort.v1') || 'null')")
        require(profile and profile["pace"] == "Balanced day",
                "comfort preferences save in this browser only")
        page.locator("#addBreak").click()
        journey = page.evaluate("JSON.parse(localStorage.getItem('kaevorynInfinityJourney') || 'null')")
        require(journey and any(s["name"] == "Comfort / rest break" for s in journey["stops"]),
                "comfort center adds a rest break to the guest journey")
        browser.close()

if __name__ == "__main__":
    main()
