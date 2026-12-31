# EVERMORE Movie Timeline Editor

## Purpose
A browser-local first-pass editor for assembling a short memory film from video clips selected by the user.

## Current capabilities
- Select multiple local video files.
- Read clip duration metadata in the browser.
- Reorder clips with move-up and move-down controls.
- Set each clip's start and end trim points.
- Preview a frame from the first clip.
- Render the selected ranges in order to a downloadable WebM using canvas capture and MediaRecorder.
- Add opening and closing title cards and a persistent disclosure on the video frames.
- Revoke temporary object URLs when clips are removed or the timeline is cleared.

## Deliberate limitations
- Export is silent in this first version. It does not include source clip audio, music, voice tracks, or mixing.
- It uses a brief fade to black between clips, not cross-dissolves or editable transition controls.
- No AI scene generation, photo animation, voice cloning, remote storage, uploads, or provider APIs.
- Browser codec support, memory, and performance vary. Long or high-resolution clips may fail or consume substantial device resources.
- Use only media the user has rights and permission to edit; keep original recordings unchanged.
- Imagined or AI-created scenes must be disclosed and never presented as authentic recordings of events that did not happen.

## Next production step
Add browser-tested audio tracks and music mixing, then adjustable transitions and more robust render recovery. Keep all processing local until security, rights, privacy, licensing, and cost reviews approve any external integration.
