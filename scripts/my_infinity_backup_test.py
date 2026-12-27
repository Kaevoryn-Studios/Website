#!/usr/bin/env python3
"""Browser regression tests for MY INFINITY backup and restore."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
from contextlib import contextmanager
from tempfile import TemporaryDirectory
import json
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

def require(condition, message):
    if not condition:
        raise AssertionError(message)
    print(f"PASS: {message}")

with local_site() as url, sync_playwright() as p, TemporaryDirectory() as tmp:
    browser = p.chromium.launch()
    page = browser.new_page(accept_downloads=True)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url + "infinity-data-backup.html", wait_until="networkidle")
    page.evaluate("""() => {
      localStorage.setItem('kaevorynInfinityGuestProfile.v1', JSON.stringify({name:'Backup Tester'}));
      localStorage.setItem('kaevorynInfinityJourney', JSON.stringify({stops:[{name:'Castle'}]}));
      localStorage.setItem('kaevorynInfinityParty.v1', JSON.stringify({members:[{name:'Family Tester'}]}));
      localStorage.setItem('kaevorynInfinityVacationDraft.v1', JSON.stringify({destination:'Wilds'}));
      localStorage.setItem('kaevoryn.infinityCompanion.plan.v1', JSON.stringify({plan:['show']}));
    }""")
    page.reload(wait_until="networkidle")
    require(page.locator(".record").count() == 5, "backup center lists supported local records")
    with page.expect_download() as download_info:
        page.locator("#export").click()
    download = download_info.value
    backup_path = Path(tmp) / "my-infinity-backup.json"
    download.save_as(str(backup_path))
    payload = json.loads(backup_path.read_text(encoding="utf-8"))
    require(payload["app"] == "MY INFINITY" and payload["schemaVersion"] == 1, "export has the expected app and schema version")
    require(len(payload["records"]) == 5, "export contains all five seeded records")
    # Remove one key and change another to exercise safe restore behavior.
    page.evaluate("""() => {
      localStorage.removeItem('kaevorynInfinityGuestProfile.v1');
      localStorage.setItem('kaevorynInfinityJourney', JSON.stringify({stops:[{name:'Keep Existing'}]}));
    }""")
    page.locator("#backupFile").set_input_files(str(backup_path))
    page.locator("#preview").get_by_text("Valid MY INFINITY backup").wait_for(timeout=5000)
    require(page.locator("#restore").is_enabled(), "valid backup can be previewed before restore")
    require("A saved record already exists here" in page.locator("#preview").inner_text(), "preview warns about records already on this device")
    page.locator("#restore").click()
    restored = page.evaluate("""() => ({
      profile: JSON.parse(localStorage.getItem('kaevorynInfinityGuestProfile.v1') || 'null'),
      journey: JSON.parse(localStorage.getItem('kaevorynInfinityJourney') || 'null')
    })""")
    require(restored["profile"]["name"] == "Backup Tester", "restore adds a missing guest profile")
    require(restored["journey"]["stops"][0]["name"] == "Keep Existing", "restore preserves existing data by default")
    page.locator("#overwrite").check()
    page.once("dialog", lambda dialog: dialog.accept())
    page.locator("#restore").click()
    replaced = page.evaluate("() => JSON.parse(localStorage.getItem('kaevorynInfinityJourney') || 'null')")
    require(replaced["stops"][0]["name"] == "Castle", "explicit overwrite restores the selected backup version")
    require(not errors, f"backup page has no uncaught browser errors: {errors}")
    browser.close()
