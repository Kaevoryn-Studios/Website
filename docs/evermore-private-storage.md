# EVERMORE private media storage foundation

## Current state

The existing **Infinity Accounts** Supabase project now contains an empty Storage bucket named `evermore-private`.

- **Visibility:** private (`public = false`).
- **Per-file cap:** 20 MiB.
- **Allowed media types:** JPEG, PNG, WebP, MP3, WAV, M4A/MP4 audio, MP4 video, and QuickTime video.
- **Access policies:** none have been added for this bucket.
- **Uploads:** not enabled by the website. The current EVERMORE intake remains a local-only preview.

A private bucket is not enough by itself: Supabase Storage denies file operations until Storage RLS policies explicitly allow them. This bucket is intentionally left with no policies, so it is a reserved, inaccessible destination—not an active upload service.

## Before enabling any real submission

1. **Authentication:** require a verified, signed-in account. Never accept uploads through an anonymous public form.
2. **Owner isolation:** store objects under a server-validated user UUID path and scope every operation to that owner. Do not trust a user ID supplied by the browser.
3. **Consent record:** capture separate, versioned authorization for photo/likeness and voice use, plus the submitter's authority. Record who agreed, when, and to which policy version. A checkbox alone does not establish legal authority.
4. **Review gate:** keep media unavailable to AI processing until authorization has been reviewed and approved. Deceased-person requests need an appropriate estate/rights-holder or legally authorized representative review.
5. **Original preservation:** retain the original upload unchanged and separate from edited or AI-generated derivatives.
6. **Private retrieval:** use authenticated reads or short-lived signed URLs only after owner and permission checks. Never create a public bucket or public URL for memorial media.
7. **Deletion and withdrawal:** implement owner-initiated deletion, withdrawal workflow, and a documented retention schedule before collecting anything.
8. **Abuse and safety controls:** validate file signatures as well as MIME labels, scan uploads, rate-limit requests, and audit privileged access.
9. **AI boundaries:** no voice or likeness generation until the specific permission is approved. Label all generated media and dialogue as AI-created; never imply that it restores the person or reproduces their actual thoughts.

## Explicitly not implemented

- No upload UI or network upload call.
- No Storage RLS policies, signed URLs, or public access.
- No consent or memorial metadata tables.
- No AI voice, image, or video generation.
- No real submission endpoint.

The existing page must continue to say **“Not accepting uploads yet”** until these controls are implemented and tested end to end.

## Reproducible migration

The companion SQL migration is in `supabase/migrations/20261226000100_create_evermore_private_bucket.sql`. It creates only the empty private bucket and deliberately adds no access policy.
