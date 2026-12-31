"""End-to-end regression test for the local EVERMORE Memory Journal."""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "evermore-companion-preview.html"


def main() -> None:
    assert PAGE.is_file(), f"Missing companion page: {PAGE}"
    source = PAGE.read_text(encoding="utf-8")
    required = [
        'id="memory-sort"', 'id="import-memories"', 'id="import-memory-file"',
        'id="cancel-memory-edit"', 'evermore-local-memories-v1',
        "No new memories found", "will be added to your current journal",
    ]
    for item in required:
        assert item in source, f"Missing journal safeguard or control: {item}"
        print(f"PASS source contains {item}")

    with tempfile.TemporaryDirectory() as temporary:
        backup_path = Path(temporary) / "evermore-backup.json"
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page(accept_downloads=True)
            page.on("dialog", lambda dialog: dialog.accept())
            page.goto(PAGE.as_uri())
            page.locator('.nav-item[data-go="stories"]').click()

            page.locator("#memory-title").fill("Sunday at Grandma's")
            page.locator("#memory-date").fill("1998-06-14")
            page.locator("#memory-category").select_option("Traditions")
            page.locator("#memory-story").fill("We made pancakes together.")
            page.locator("#memory-submit").click()
            page.locator("#memory-list .memory-entry").wait_for()
            page.locator("#memory-title").fill("First day of school")
            page.locator("#memory-date").fill("2001-09-04")
            page.locator("#memory-category").select_option("Milestones")
            page.locator("#memory-story").fill("A bright red backpack.")
            page.locator("#memory-submit").click()
            assert page.locator("#memory-list .memory-entry").count() == 2
            print("PASS create and save two local memories")

            first = page.locator("#memory-list .memory-entry").filter(has_text="Sunday at Grandma's")
            first.locator("button", has_text="EDIT STORY").click()
            page.locator("#memory-story").fill("We made pancakes and laughed together.")
            page.locator("#memory-submit").click()
            assert page.locator("#memory-list").inner_text().count("We made pancakes and laughed together.") == 1
            assert page.locator("#memory-list .memory-entry").count() == 2
            print("PASS edit an existing story without creating a duplicate")

            page.locator("#memory-sort").select_option("title")
            titles = page.locator("#memory-list .memory-entry > strong").all_text_contents()
            assert titles == sorted(titles, key=str.casefold), titles
            print("PASS sort stories alphabetically")

            with page.expect_download() as download_info:
                page.locator("#export-memories").click()
            download_info.value.save_as(str(backup_path))
            backup = json.loads(backup_path.read_text(encoding="utf-8"))
            assert backup["format"] == "evermore-local-memories-v1"
            assert len(backup["memories"]) == 2
            print("PASS export a valid two-memory backup")

            page.locator("#clear-memories").click()
            assert page.locator("#memory-list .memory-entry").count() == 0
            page.locator("#import-memory-file").set_input_files(str(backup_path))
            page.wait_for_function("document.querySelector('#memory-status').textContent.includes('2 memories restored')")
            assert page.locator("#memory-list .memory-entry").count() == 2
            assert "2 memories restored" in page.locator("#memory-status").inner_text()
            assert "We made pancakes and laughed together." in page.locator("#memory-list").inner_text()
            print("PASS restore backup and preserve edited story content")

            page.locator("#import-memory-file").set_input_files(str(backup_path))
            page.wait_for_function("document.querySelector('#memory-status').textContent.includes('No new memories found')")
            assert page.locator("#memory-list .memory-entry").count() == 2
            assert "No new memories found" in page.locator("#memory-status").inner_text()
            print("PASS repeated restore skips duplicate memory IDs")

            target = page.locator("#memory-list .memory-entry").filter(has_text="First day of school")
            target.locator("button", has_text="DELETE").click()
            assert page.locator("#memory-list .memory-entry").count() == 1
            print("PASS delete one story without deleting the others")
            browser.close()

    print("All EVERMORE local journal browser checks passed.")


if __name__ == "__main__":
    main()
