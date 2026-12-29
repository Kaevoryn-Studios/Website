# EVERMORE Talking Portrait Engine Evaluation

**Status:** research decision; no engine deployed or connected  
**Decision:** evaluate MuseTalk 1.5 as the first offline proof-of-concept candidate. Do not connect it to production media intake yet.

## Product requirement

The first EVERMORE animation path must take:
- one family-authorized portrait;
- one authentic recording supplied by the family;
- the unchanged original image and audio as preserved source assets.

The generated result is an AI animation of a still image, not the deceased person's return, awareness, or a newly recorded statement. The interface must disclose that the face movement is AI-generated and that the audio is an original recording. Do not synthesize new speech or clone a voice in this workflow.

## Candidate: MuseTalk 1.5

Official project: https://github.com/TMElyralab/MuseTalk

The upstream project provides audio-driven lip-synchronization inference code and model weights. Its README describes support for multiple languages, a 256 × 256 face region, and real-time performance on a Tesla V100. The README's Gradio demo section reports a Windows test on an NVIDIA GeForce RTX 3050 Ti laptop GPU with 4 GB VRAM and approximately five minutes to generate an eight-second video in fp16 mode. These are upstream-reported test conditions, not a guarantee for EVERMORE or another computer.

### Licensing is not one blanket permission

The upstream Commercial Use FAQ says the official MuseTalk 1.5 code is MIT-licensed and permits commercial inference of the official model. It separately says commercial use of the released weights needs confirmation with the HDTF project maintainers. It also requires third-party code and pretrained weights to comply with their own licenses. Therefore:
- do not treat the code license as blanket permission for every model weight, dataset, dependency, or checkpoint;
- confirm HDTF terms with its maintainers before any commercial use of the official weights;
- inspect the current NOTICE, model-card/weight license, and every third-party dependency/checkpoint;
- record exact revisions, hashes, provenance, and notices before any reproducible test.

Official upstream sources:
- https://github.com/TMElyralab/MuseTalk
- https://github.com/TMElyralab/MuseTalk/blob/main/README.md
- https://github.com/MRzzm/HDTF

## Known quality and integration risks

- Face-region processing is limited to a 256 × 256 region in the upstream description; output may not preserve all fine facial details.
- Real-time performance claims are hardware-specific. A tested 4 GB RTX 3050 Ti demo took about five minutes for an eight-second fp16 result.
- Every dependency and checkpoint needs its own license and provenance review before distribution or commercial use.
- The model must be tested with a rights-cleared fictional sample before any real family media is used.
- Results need human review for synchronization, identity fidelity, artifacts, and respectful presentation.

## Cost and privacy boundary

- No paid inference API, GPU service, or hosting plan is authorized by this evaluation.
- Do not upload real family photos or recordings to public demos or third-party spaces.
- Do not route media through the existing website preview. That page is local-only.
- Do not enable Supabase media uploads or object access. The existing media readiness gate remains closed until the secure intake, quarantine/scanning, authorization, controlled retrieval, deletion, and independent review requirements pass.
- The initial proof-of-concept should run locally with fictional or explicitly licensed test media. If suitable GPU hardware is unavailable, stop and present the hardware/cost requirement rather than silently switching to a paid service.

## Next proof-of-concept

1. Check the local computer's operating system, NVIDIA GPU/VRAM, driver, CUDA compatibility, Python, FFmpeg, and available disk space.
2. Pin a specific upstream MuseTalk commit/release and record its exact license and dependency versions.
3. Audit every required checkpoint and third-party license, especially the HDTF-related terms.
4. Prepare a fictional portrait and a separately recorded, rights-cleared sample voice clip.
5. Run inference locally on compatible GPU hardware only.
6. Compare output against the original audio and image; document artifacts and failure cases.
7. Keep the output labeled as AI animation and retain the original source files unchanged.
8. Only after review, design a server-side job flow that keeps media private and enforces family authorization at every stage.

A step-by-step local preparation guide is in [evermore-talking-portrait-local-poc-runbook.md](evermore-talking-portrait-local-poc-runbook.md).

## Release gate

This evaluation does not mean the animation engine is installed, operational, or ready for users. EVERMORE remains a local preview for this feature. No media upload, cloud processing, voice cloning, or automatic video export is enabled.
