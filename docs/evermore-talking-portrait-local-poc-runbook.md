# EVERMORE Talking Portrait — Local Proof-of-Concept Runbook

**Status:** prepared instructions only; no engine installed, no model weights downloaded, and no inference run.  
**Candidate:** MuseTalk 1.5, subject to the gates below.  
**Cost rule:** local-only evaluation. Do not start a hosted GPU, paid API, subscription, or upgrade.

## 1. What this prototype is intended to prove

Use a fictional or explicitly licensed portrait and a separately recorded, rights-cleared voice clip. The model should animate mouth movement to match that audio. It must not synthesize new speech or clone a voice for this first EVERMORE path.

Keep the source portrait and audio unchanged. Store generated output separately and label it clearly: **AI-generated facial animation synchronized to an authentic recording**. Do not present the result as the deceased person returning, being conscious, or saying words that were not in the original recording.

## 2. Candidate and licensing gates

Official upstream project: https://github.com/TMElyralab/MuseTalk

The upstream README documents MuseTalk 1.5 inference and reports that its demo was tested on a Windows laptop with an NVIDIA RTX 3050 Ti 4 GB VRAM; its example says an eight-second fp16 generation takes about five minutes on that test setup. This is an upstream example, not a guarantee that another machine will work.

Before downloading or using anything:
- Review the current MuseTalk repository license and NOTICE file.
- Review the current official MuseTalk 1.5 model-weight license and provenance.
- Upstream's commercial-use FAQ says commercial use of the released weights needs HDTF permission/confirmation; do not treat code MIT licensing as permission for every checkpoint or dataset.
- Review each third-party dependency and checkpoint separately (including face parsing/detection/pose, VAE, Whisper, and any replacements).
- Record the exact upstream commit/release, exact model revision, file hashes, and license notices in the project before a reproducible test.
- If any required model's provenance or license is unclear, stop. Do not substitute a random mirror or community re-upload.

No production or commercial use is approved by this runbook. This is a candidate evaluation only.

## 3. Check the local computer before installing

Open PowerShell on Windows or a terminal on Linux and run:

```powershell
# Windows PowerShell
nvidia-smi
python --version
ffmpeg -version
```

On Linux, run the same commands in a shell. A missing `nvidia-smi` means an NVIDIA GPU/driver is not visible to the system; CPU inference is not assumed to be practical. A missing FFmpeg means the media toolchain is incomplete.

Do not install CUDA, drivers, Python packages, or model files until the machine's operating system, GPU model, VRAM, driver/CUDA compatibility, and available disk space have been checked. The upstream model and supporting weights require substantial downloads and disk space; the exact total depends on the selected checkpoint bundle.

## 4. Controlled local setup — only after hardware and license review

1. Create a separate, non-synced local workspace. Do not use a public demo, shared family folder, cloud drive, or production EVERMORE bucket.
2. Select a specific upstream MuseTalk 1.5 commit or release. Pin it; do not use an unpinned `main` checkout for a reproducible test.
3. Create an isolated Python environment using the exact Python/CUDA versions supported by that pinned upstream revision.
4. Install only the dependencies documented for that revision. Preserve dependency lock information and license notices.
5. Obtain model files only from the official, verified sources named by the upstream project after their terms have been reviewed. Record hashes.
6. Run the upstream inference example against the fictional sample. Keep all inputs and outputs local.
7. Do not expose a Gradio/demo server to the internet. Bind any temporary local UI to localhost only and shut it down after testing.

The commands and versions are intentionally not hard-coded here: upstream requirements can change, and guessing a CUDA/PyTorch combination could break the machine or install incompatible binaries. Pinning must happen against the selected release, not an invented version.

## 5. Evaluation checklist

For every test, record:
- hardware, driver, CUDA, Python, FFmpeg, model revision, and dependency revisions;
- input image/audio format, duration, and resolution;
- generation time and peak GPU memory;
- lip-sync alignment and audio continuity;
- identity drift, facial artifacts, jitter, teeth/eye distortion, and frame stability;
- whether the result is respectful and recognizable without misleading viewers;
- whether original photo and audio remain byte-for-byte unchanged;
- whether the output carries a persistent AI-animation disclosure.

A failed or low-quality result is a valid test outcome. Do not silently improve it by replacing the authentic voice with generated speech.

## 6. No-NVIDIA path and local memory-film export

The browser studio now includes a separate local-only memory-film export path. With a supported browser, a selected still image and an authentic audio recording can be rendered to a WebM video with gentle camera movement and a persistent disclosure that it contains an original recording and no AI animation. This does not require an NVIDIA GPU because it uses browser canvas and media recording APIs. It is a simple photo-and-audio film, not a talking portrait, face reenactment, or phoneme-accurate lip-sync. Browser codec support varies; the page reports when local recording is unavailable. The exported file is created in the browser and must be downloaded before leaving the page.

Because the user's computer does not have an NVIDIA GPU, do not proceed with the MuseTalk GPU inference route on that machine. Do not assume CPU inference will be usable or move to a paid hosted GPU. The local WebM memory-film path is the no-cost fallback that can be completed without an AI model; true AI facial animation remains unimplemented and needs a separately evaluated CPU/browser-compatible model with verified licensing and realistic performance.

## 7. EVERMORE production integration remains blocked

This local test does not authorize or implement:
- upload of family photos or recordings;
- cloud GPU processing or hosted inference;
- Supabase object writes, signed upload URLs, or public access;
- family media retrieval or sharing;
- voice cloning or generated dialogue;
- server-side or AI-generated production memory-film rendering/export (the separate local browser-based WebM export is available in the studio).

Before production media can be accepted, EVERMORE still needs independently reviewed authority and permission workflows, MFA/session/recovery and rate-limit controls, private quarantine storage, file-signature validation, malware scanning that fails closed, exact-object upload capabilities, fresh authorization on every read, short-lived retrieval links, revocation/withdrawal, verified deletion of originals and derivatives, retention/backup/incident processes, and cross-family security tests.

The existing media-readiness gate remains closed. Passing website CI does not prove this media pipeline is safe.

## 8. No-cost decision

A local test can avoid inference-service fees only if suitable compatible hardware is already available. Model downloads consume disk space and bandwidth; electricity and hardware are not cost-free. If the computer lacks suitable hardware, stop and report the limitation. Do not move the job to a paid GPU or API without explicit approval.

## Official references

- MuseTalk source and inference instructions: https://github.com/TMElyralab/MuseTalk
- MuseTalk upstream README: https://github.com/TMElyralab/MuseTalk/blob/main/README.md
- MuseTalk upstream commercial-use FAQ and third-party dependency notes: see the Commercial Use FAQ and NOTICE linked from the official README.
