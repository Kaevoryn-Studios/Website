from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def open_page(page, filename, width=390):
    page.set_viewport_size({"width": width, "height": 844})
    page.goto((ROOT / filename).as_uri(), wait_until="load")
    page.wait_for_timeout(100)


def main():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(reduced_motion="reduce")

        # Family Home: primary destinations are present and the mobile layout
        # does not introduce horizontal page overflow.
        open_page(page, "evermore-family-home.html")
        assert page.get_by_role("heading", name="Family Home").count() == 1
        for href in (
            "evermore-family-story-studio.html",
            "evermore-family-albums.html",
            "evermore-memory-garden.html",
            "evermore-family-time-capsules.html",
            "evermore-family-story-review.html",
            "evermore-evidence-ledger.html",
            "evermore-permission-center.html",
            "evermore-legacy-controls.html",
            "evermore-handoff-readiness.html",
            "evermore-launch-readiness.html",
            "evermore-timeless.html",
        ):
            assert page.locator(f'a[href="{href}"]').count() > 0, href
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")

        sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
        for filename in (
            "evermore.html",
            "evermore-family-home.html",
            "evermore-family-story-studio.html",
            "evermore-memory-garden.html",
            "evermore-family-story-review.html",
            "evermore-legacy-controls.html",
            "evermore-family-time-capsules.html",
            "evermore-legacy-handoff.html",
            "evermore-handoff-readiness.html",
            "evermore-launch-readiness.html",
        ):
            assert f"/{filename}</loc>" in sitemap, f"sitemap includes {filename}"

        open_page(page, "evermore.html")
        assert page.locator('a[href="evermore-family-home.html"]').count() > 0

        # Memory Garden: preview updates and clears locally without a submit
        # endpoint or a persistence mechanism.
        open_page(page, "evermore-memory-garden.html")
        page.locator("#title").fill("A family memory")
        page.locator("#words").fill("A story worth keeping.")
        page.locator("#name").fill("Grandma")
        page.locator("#update").click()
        assert page.locator("#preview-title").inner_text() == "A family memory"
        assert page.locator("#preview-words").inner_text() == "A story worth keeping."
        assert "Grandma" in page.locator("#preview-meta").inner_text()
        assert "Nothing has been saved" in page.locator("#status").inner_text()
        page.locator("#clear").click()
        assert page.locator("#preview-title").inner_text() == "A moment remembered"
        assert "Nothing was saved or transmitted" in page.locator("#status").inner_text()
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")

        # Launch Readiness: all 24 planning checks work, progress is accurate,
        # and reset clears the browser-only checklist.
        open_page(page, "evermore-launch-readiness.html")
        boxes = page.locator(".check input")
        assert boxes.count() == 24
        assert page.locator("#count").inner_text() == "0 of 24 planning checks marked"
        boxes.nth(0).check()
        assert page.locator("#count").inner_text() == "1 of 24 planning checks marked"
        width = page.locator("#bar").evaluate("(el) => parseFloat(el.style.width)")
        assert abs(width - (100 / 24)) < 0.001
        page.locator("#reset").click()
        assert page.locator("#count").inner_text() == "0 of 24 planning checks marked"
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")

        browser.close()


if __name__ == "__main__":
    main()
