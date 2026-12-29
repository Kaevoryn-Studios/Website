"""Browser regression test for EVERMORE's local-only memory-film export."""
from __future__ import annotations

import base64
import math
import struct
import tempfile
import wave
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "evermore-talking-portrait-studio.html"

# A tiny valid PNG and a short silent/tonal WAV are generated locally for testing.
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/"
    "XioAAAAASUVORK5CYII="
)


def make_wav(path: Path) -> None:
    sample_rate = 16_000
    duration = 1.4
    with wave.open(str(path), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(sample_rate)
        frames = bytearray()
        for index in range(int(sample_rate * duration)):
            sample = int(1800 * math.sin(2 * math.pi * 330 * index / sample_rate))
            frames.extend(struct.pack("<h", sample))
        output.writeframes(frames)


def main() -> None:
    assert PAGE.is_file(), f"Missing studio page: {PAGE}"
    source = PAGE.read_text(encoding="utf-8")
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    checks = {
        "studio page is discoverable in the public sitemap": "evermore-talking-portrait-studio.html</loc>" in sitemap,
        "local-only status and explicit no-upload disclosure": "LOCAL PREVIEW ONLY" in source and "not uploaded" in source.lower(),
        "still-photo film clearly distinguished from AI lip-sync": "not talking-portrait animation or lip-sync" in source,
        "export includes persistent original-recording disclosure": "ORIGINAL RECORDING · NO AI ANIMATION" in source,
        "browser-native MediaRecorder export is implemented": "new MediaRecorder" in source,
        "WebM browser capability fallback is present": "cannot record a local WebM film" in source,
        "photo and audio file-size limits are enforced": "20*1024*1024" in source and "30*1024*1024" in source,
        "temporary photo, audio, and film URLs are revoked": "URL.revokeObjectURL" in source and "revoke(filmUrl)" in source,
        "no remote upload or API submission is implemented": "fetch(" not in source and "XMLHttpRequest" not in source and "FormData" not in source,
    }
    for label, passed in checks.items():
        print(("PASS " if passed else "FAIL ") + label)
    if not all(checks.values()):
        raise SystemExit(1)

    with tempfile.TemporaryDirectory() as temporary:
        photo_path = Path(temporary) / "test-portrait.png"
        audio_path = Path(temporary) / "test-voice.wav"
        photo_path.write_bytes(PNG)
        make_wav(audio_path)

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page(accept_downloads=True)
            page.goto(PAGE.as_uri())
            page.locator("#portrait-file").set_input_files(str(photo_path))
            page.locator("#voice-file").set_input_files(str(audio_path))
            assert page.locator("#film-button").is_enabled(), "Film button did not enable after selecting both files"
            page.locator("#film-button").click()
            page.locator("#film-download").wait_for(state="visible", timeout=20_000)
            download = page.locator("#film-download")
            assert "DOWNLOAD MEMORY FILM" in download.inner_text()
            assert "no face animation was generated" in page.locator("#film-status").inner_text().lower()
            result = page.evaluate(
                """async () => {
                    const link = document.querySelector('#film-download');
                    const response = await fetch(link.href);
                    const blob = await response.blob();
                    return { type: blob.type, size: blob.size };
                }"""
            )
            assert result["type"].startswith("video/webm"), result
            assert result["size"] > 1000, result
            print(f"PASS real browser export produced {result['type']} ({result['size']} bytes)")

            page.locator("#clear-button").click()
            assert page.locator("#film-button").is_disabled(), "Film button remained enabled after clearing"
            assert page.locator("#film-download").is_hidden(), "Download link remained visible after clearing"
            print("PASS clear action removes local selections and hides the download")

            browser.close()

    print(f"All {len(checks) + 3} EVERMORE Talking Portrait Studio checks passed.")


if __name__ == "__main__":
    main()
