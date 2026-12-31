"""Browser regression test for the local EVERMORE movie timeline editor."""
from __future__ import annotations
import base64
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "evermore-movie-timeline-editor.html"

def main() -> None:
    assert PAGE.is_file(), f"Missing timeline editor: {PAGE}"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(accept_downloads=True)
        page.goto(PAGE.as_uri())
        synthetic = page.evaluate("""async () => {
            const canvas = document.createElement('canvas');
            canvas.width = 320; canvas.height = 180;
            const context = canvas.getContext('2d');
            const stream = canvas.captureStream(12);
            const recorder = new MediaRecorder(stream, {mimeType: 'video/webm'});
            const chunks = [];
            recorder.addEventListener('dataavailable', event => { if (event.data.size) chunks.push(event.data); });
            const stopped = new Promise(resolve => recorder.addEventListener('stop', resolve, {once:true}));
            recorder.start();
            const start = performance.now();
            await new Promise(resolve => {
                const paint = now => {
                    context.fillStyle = 'hsl(' + (Math.floor((now-start)/8)%360) + ' 70% 45%)';
                    context.fillRect(0,0,320,180);
                    context.fillStyle = '#fff'; context.font = '24px sans-serif';
                    context.fillText('EVERMORE TEST', 35, 95);
                    if (now-start < 1300) requestAnimationFrame(paint); else resolve();
                };
                requestAnimationFrame(paint);
            });
            recorder.stop(); await stopped; stream.getTracks().forEach(track => track.stop());
            const blob = new Blob(chunks, {type:'video/webm'});
            const bytes = new Uint8Array(await blob.arrayBuffer());
            let binary = ''; for (const byte of bytes) binary += String.fromCharCode(byte);
            return btoa(binary);
        }""")
        clip_bytes = base64.b64decode(synthetic)
        assert len(clip_bytes) > 1000, "Could not generate a synthetic browser test clip"
        page.locator("#clipFiles").set_input_files({
            "name": "evermore-synthetic-test.webm",
            "mimeType": "video/webm",
            "buffer": clip_bytes,
        })
        page.wait_for_function("document.querySelectorAll('.clip').length === 1", timeout=30_000)
        print("PASS local WebM clip imports, including when duration metadata is missing")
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
