# EVERMORE video production workflow

Status: **planning and local checklist only**. No generation provider is connected. No real family media may be uploaded until the separate intake/security and permission gates pass.

## Goal

Move from a storyboard to an edited, clearly disclosed tribute film without relying on one prompt to produce a continuous multi-scene movie. Generate short, independent shots; assemble them in a conventional editor; keep source recordings separate from synthetic scenes.

## Production stages

1. **Purpose and authority**
   - Identify whether the work is fictional, uses a living person's likeness, or depicts a deceased person.
   - Verify documented legal authority and purpose-specific permission for each person's likeness, voice, and source assets.
   - Family relationship alone is not sufficient evidence of authority.
   - Keep original photos, videos, and voice recordings unchanged and distinguish them from generated outputs.
2. **Pre-production**
   - Create a character continuity sheet with stable descriptions, wardrobe, age range, and visual direction.
   - Create one prompt per shot: one action, one camera setup, one setting, restrained motion.
   - Avoid complex prop continuity and exact on-screen text. Add titles, labels, and typography in editing.
   - Prefer separate establishing, portrait, and action shots rather than one long multi-action prompt.
3. **Provider evaluation**
   - Test with fictional material only.
   - Compare facial consistency, motion quality, anatomy, camera control, unwanted scene changes, resolution, watermark, output rights, commercial license, data retention, training use, deletion controls, cost, and free-tier limitations.
   - Record provider/model/version, date, prompt, reference asset provenance, settings, and accepted/rejected decision for each shot.
   - No paid credits, hosted GPU, or subscription without explicit budget approval.
4. **Generation and quality control**
   - Generate one low-risk test shot first.
   - Review every frame for facial drift, unnatural hands/limbs, flicker, unintended props, clothing changes, and misleading realism.
   - Reject or regenerate a failed shot; do not try to repair an unsafe identity or authorization issue with prompting.
   - Do not generate synthetic dialogue/voice in the first milestone. Preserve original audio as original audio.
5. **Assembly**
   - Import approved clips into a separate editor.
   - Arrange story order; trim; apply a consistent color grade; balance audio; add licensed/user-owned music and transitions.
   - Add title and disclosure as separate edit layers, not generator text.
   - Export a review copy and obtain the required family/authorized reviewer approval before sharing.
6. **Delivery and lifecycle**
   - Label the film and each relevant segment as AI-created/imagined.
   - Keep provenance and approval records.
   - Define private-by-default access, withdrawal, deletion, retention, and incident response before any hosted asset workflow.

## First demonstration: One More Moment

Use fictional characters only:
1. Daughter remembers her father while looking at a photo.
2. Separate subtle portrait close-up of the father smiling.
3. Empty ballroom establishing shot.
4. Clearly imagined father-daughter slow dance.
5. Empty dance floor closing shot; add EVERMORE title and disclosure in editing.

These are independent clips. The editing stage creates continuity. Do not force the generator to preserve an exact physical photograph, stand, furniture, or room layout between unrelated shots.

## Provider integration architecture — future only

When readiness gates pass, use a provider-neutral adapter rather than hard-coding a single video vendor into the website:

- **Project manifest:** title, purpose, disclosure, scene order, character references, and user-approved settings.
- **Asset authorization:** server-verified actor, asset ownership, purpose scope, rights/consent version, withdrawal state.
- **Generation job:** one shot at a time; provider/model/version, prompt, approved references, requested duration, cost estimate, and idempotency key.
- **Provider adapter:** submit, poll, cancel, and retrieve result through a server-side secret. Never expose provider keys in browser code.
- **Quarantine and review:** generated output is private and untrusted until malware/format checks, provenance checks, and human review complete.
- **Edit manifest:** accepted clip IDs, ordering, trims, music/license metadata, disclosure, and export settings.
- **Audit and deletion:** record approvals and provider job IDs without logging sensitive media or tokens; support withdrawal and verified deletion.

No direct browser-to-provider calls with secret keys. No public buckets. No generation job until permission, security, license, cost, and provider terms are approved.

## Release gates

- **Gate A — account security and authorization:** existing EVERMORE intake audit remains NOT READY. Complete account-security, legal authority, and permission requirements.
- **Gate B — private intake:** server-side upload reservation, quarantine, content validation, malware scanning, quotas, and fail-closed behavior.
- **Gate C — review and retrieval:** human release review, owner/purpose-checked retrieval, cross-account isolation, revocation.
- **Gate D — lifecycle and operations:** deletion/retention, backup expiry, incident response, monitoring, restore tests, independent security review.
- **Gate E — generation provider:** rights/terms review, data-processing and deletion terms, model provenance/licensing, quality evaluation, and explicit budget approval.

## What is implemented now

- Local-only storyboard planner with editable scene prompts and JSON export.
- Local-only video production checklist page with fictional sample shots.
- No uploads, cloud media storage, voice cloning, AI video generation, or paid provider integration.
