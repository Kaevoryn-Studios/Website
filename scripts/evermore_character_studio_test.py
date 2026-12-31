"""Browser interaction test for EVERMORE Character Studio."""
from __future__ import annotations
import json
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "evermore-character-studio.html"

def main() -> None:
    assert PAGE.is_file(), f"Missing Character Studio page: {PAGE}"
    with tempfile.TemporaryDirectory() as temporary:
        output_dir = Path(temporary)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page(accept_downloads=True)
            page.goto(PAGE.as_uri())
            cards = page.locator(".character")
            assert cards.count() == 1, f"Expected one starter character; found {cards.count()}"
            assert cards.nth(0).locator('[data-field="name"]').input_value() == "Maya"
            page.locator("#buildPrompt").click()
            prompt = page.locator("#promptOutput").input_value()
            assert "Maya" in prompt and "Long dark-brown wavy hair, side part" in prompt
            assert "golden light" in prompt.lower()
            print("PASS starter character details are included in the scene prompt")
            page.locator("#addCharacter").click()
            assert cards.count() == 2, "Add character did not create a second profile"
            second = cards.nth(1)
            second.locator('[data-field="name"]').fill("Eli")
            second.locator('[data-field="face"]').fill("Square face, friendly smile")
            second.locator('[data-field="hair"]').fill("Short curly black hair")
            page.locator("#buildPrompt").click()
            prompt = page.locator("#promptOutput").input_value()
            assert "Maya" in prompt and "Eli" in prompt and "Short curly black hair" in prompt
            print("PASS multiple character identities are combined into one scene prompt")
            second.locator(".remove-character").click()
            assert cards.count() == 1, "Remove character did not remove the selected profile"
            page.locator("#buildPrompt").click()
            assert "Eli" not in page.locator("#promptOutput").input_value()
            print("PASS removing a character also removes it from the next prompt")
            with page.expect_download() as download_info:
                page.locator("#downloadProfile").click()
            download = download_info.value
            target = output_dir / download.suggested_filename
            download.save_as(target)
            profile = json.loads(target.read_text(encoding="utf-8"))
            assert profile["type"] == "fictional-character-reference"
            assert len(profile["characters"]) == 1 and profile["characters"][0]["name"] == "Maya"
            print("PASS character JSON export contains the current profile")
            with page.expect_download() as download_info:
                page.locator("#downloadPrompt").click()
            prompt_download = download_info.value
            prompt_target = output_dir / prompt_download.suggested_filename
            prompt_download.save_as(prompt_target)
            assert "Maya" in prompt_target.read_text(encoding="utf-8")
            print("PASS scene prompt text export contains the character reference")
            browser.close()
    print("All 5 EVERMORE Character Studio browser interaction checks passed.")

if __name__ == "__main__":
    main()
