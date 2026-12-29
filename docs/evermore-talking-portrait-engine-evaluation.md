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

The upstream project describes audio-driven lip synchronization, supports multiple languages including English, and publishes inference code and model weights. Its repository states that the code is MIT-licensed and discusses commercial use of its official model weights. However, it also flags HDTF training-data questions and requires checking licenses for third-party models and weights (including face parsing, detection, pose, and VAE components).

The project reports real-time performance on a high-end NVIDIA GPU (Tesla V100 in its overview). This is not a browser-only feature and should not be assumed to run on GitHub Pages, Cloudflare Workers, or a typical phone. A hosted GPU may incur charges; a local GPU may be required for a no-cloud prototype.

## Known quality and integration risks

- Face-region processing is limited (the upstream overview describes a 256 × 256 face region).
- Upstream notes identity-detail loss and frame jitter as limitations.
- Each dependency and checkpoint needs its own license and provenance review before distribution or commercial use.
- The model must be tested with a rights-cleared fictional sample before any real family media is used.
- Results need human review for synchronization, identity fidelity, artifacts, and respectful presentation.

## Cost and privacy boundary

- No paid inference API, GPU service, or hosting plan is authorized by this evaluation.
- Do not upload real family photos or recordings to public demos or third-party spaces.
- Do not route media through the existing website preview. That page is local-only.
- Do not enable Supabase media uploads or object access. The existing media readiness gate remains closed until the secure intake, quarantine/scanning, authorization, controlled retrieval, deletion, and independent review requirements pass.
- The initial proof-of-concept should run locally with fictional or explicitly licensed test media. If suitable GPU hardware is unavailable, stop and present the hardware/cost requirement rather than silently switching to a paid service.

## Proposed next proof-of-concept

1. Pin an upstream MuseTalk release and record its exact license and dependency versions.
2. Audit every required checkpoint and third-party license, especially the HDTF-related terms.
3. Prepare a small fictional portrait and a separately recorded, rights-cleared sample voice clip.
4. Run inference locally on compatible GPU hardware only.
5. Compare output against the original audio and image; document artifacts and failure cases.
6. Keep the output labeled as AI animation and retain the original source files unchanged.
7. Only after review, design a server-side job flow that keeps media private and enforces family authorization at every stage.

## Release gate

This evaluation does not mean the animation engine is installed, operational, or ready for users. EVERMORE remains a local preview for this feature. No media upload, cloud processing, voice cloning, or automatic video export is enabled.
