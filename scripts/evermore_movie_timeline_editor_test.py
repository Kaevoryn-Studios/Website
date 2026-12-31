"""Browser regression test for the local EVERMORE movie timeline editor."""
from __future__ import annotations
import shutil
import subprocess
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "evermore-movie-timeline-editor.html"

def find_ffmpeg() -> str:
    candidate = shutil.which("ffmpeg")
    if candidate:
        return candidate
    bundled = sorted(Path.home().glob(".cache/ms-playwright/ffmpeg-*/ffmpeg-linux"))
    if bundled:
        return str(bundled[-1])
    raise RuntimeError("FFmpeg is needed to create a deterministic test video.")

def make_clip(folder: Path) -> Path:
    # Use raw RGB frames rather than an image sequence: Playwright's tiny
    # bundled FFmpeg omits the image2 sequence demuxer on some runners.
    raw_frames = bytearray()
    for frame in range(18):
        for y in range(90):
            for x in range(160):
                raw_frames.extend(((x + frame * 11) % 256, (y * 2 + frame * 7) % 256, (x + y + frame * 13) % 256))
    raw_path = folder / "frames.rgb"
    raw_path.write_bytes(raw_frames)
    output = folder / "evermore-synthetic-test.webm"
    subprocess.run([
        find_ffmpeg(), "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", "160x90",
        "-framerate", "12", "-i", str(raw_path),
        "-frames:v", "18", "-an", "-c:v", "libvpx", "-deadline", "realtime",
        "-cpu-used", "8", str(output),
    ], check=True, timeout=30)
    return output

def main() -> None:
    assert PAGE.is_file(), f"Missing timeline editor: {PAGE}"
    with tempfile.TemporaryDirectory() as temporary:
        clip_path = make_clip(Path(temporary))
        assert clip_path.stat().st_size > 1000
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page(accept_downloads=True)
            page.on("pageerror", lambda error: print("BROWSER PAGE ERROR:", error))
            page.on("console", lambda message: print("BROWSER CONSOLE:", message.text) if message.type == "error" else None)
            page.goto(PAGE.as_uri())
            page.locator("#clipFiles").set_input_files(str(clip_path))
            page.wait_for_function("document.querySelectorAll('.clip').length === 1", timeout=20_000)
            print("PASS local video clip imports and appears on the timeline")
            end_field = page.locator('.clip input[aria-label$="End (seconds)"]')
            end_field.fill("0.8")
            end_field.press("Tab")
            assert "0.8 seconds selected" in page.locator("#summary").inner_text()
            print("PASS clip in/out controls update the selected timeline duration")
            page.locator("#previewBtn").click()
            page.wait_for_function("document.querySelector('#status').textContent.includes('Previewing')", timeout=10_000)
            print("PASS first-clip preview renders locally")
            page.locator("#exportBtn").click()
            page.locator("#download").wait_for(state="visible", timeout=30_000)
            result = page.evaluate("""async () => {
                const link = document.querySelector('#download');
                const response = await fetch(link.href);
                const blob = await response.blob();
                return {type: blob.type, size: blob.size};
            }""")
            assert result["type"].startswith("video/webm") and result["size"] > 1000, result
            print(f"PASS browser rendered a local {result['type']} film ({result['size']} bytes)")
            browser.close()
    print("All 4 EVERMORE Movie Timeline Editor browser checks passed.")

if __name__ == "__main__":
    main()
