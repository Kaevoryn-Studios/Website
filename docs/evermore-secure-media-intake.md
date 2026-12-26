# EVERMORE secure media intake — release gate

Status: **foundation only; uploads are not enabled**.

## Production foundation

Migration `20261226190756_evermore_secure_media_registry_foundation` creates two tables in the unexposed `private` schema:

- `private.evermore_media_assets`: server-only metadata for ownership, the related permission request, fixed private bucket, owner-prefixed object path, allowed declared MIME type, byte limit, detected MIME, SHA-256, scan state, lifecycle state, and retention/deletion timestamps.
- `private.evermore_media_asset_events`: append-oriented event history for upload, scanning, review, retention, deletion, and access revocation.

Both tables have RLS enabled and all privileges revoked from `PUBLIC`, `anon`, and `authenticated`. There are no client policies, no browser-readable registry, and no client upload path. The schema alone does not enable any lifecycle transition.

## Current storage posture

- Bucket: `evermore-private`; `public=false`.
- Current maximum object size: 20 MiB.
- Allowed bucket MIME declarations: JPEG, PNG, WebP, MP3, WAV, MP4 audio, M4A audio, MP4 video, QuickTime video.
- No EVERMORE Storage object policies were found during this review.
- Do not add owner-facing Storage policies that permit direct upload or download. Future transfers must be mediated by a server-side endpoint that checks the authenticated owner, active purpose-specific permission request, quota, file signature, and lifecycle state before issuing a short-lived signed URL.
- Object keys must be generated server-side as `<auth-user-uuid>/<random-uuid>`; never accept a caller-supplied bucket or path.

## Required future upload pipeline

1. Authenticate the account using a verified JWT; never trust client-supplied owner IDs or editable `user_metadata`.
2. Check that the referenced permission request belongs to the authenticated owner, is submitted and not withdrawn, matches the intended purpose, and has completed a separate human authority review. A request or a self-reported rights label is not proof of legal authority.
3. Reserve a registry row server-side; enforce quotas, rate limits, the 20 MiB cap, and a small allowlist.
4. Accept bytes only through a controlled quarantine path. Verify file signatures/magic bytes independently of the browser MIME declaration; reject mismatches, malformed files, archives, executables, and unsupported codecs.
5. Compute SHA-256 server-side. Run malware scanning in an isolated scanner. A scan error, timeout, or unavailable scanner must fail closed.
6. Keep originals inaccessible while quarantined. Do not generate thumbnails, transcripts, embeddings, voice models, likenesses, or previews before a clean scan and separate purpose authorization.
7. Require a second human release decision before moving an asset into private family archive status. A reviewer approval must not imply permission for voice cloning, likeness generation, AI conversation, or public sharing.
8. Serve access only through short-lived, owner-checked signed URLs after every authorization check. Never make the bucket public.
9. Support withdrawal, access revocation, deletion requests, object deletion verification, retention expiry, and audit events. Document backup expiry and legal holds before accepting real family media.
10. Add rate limiting, abuse reporting, incident response, breach handling, privacy notice, terms, data export, and tested restore/deletion procedures.

## Explicitly not shipped

- No upload form or upload endpoint.
- No signed URL issuer.
- No malware scanner or scan claim.
- No public Storage policies or direct browser upload.
- No AI processing, transcription, face recognition, voice cloning, likeness generation, or memorial conversation.
- No reviewer account provisioned by this release.

The database registry is a locked foundation only. Keep intake closed until the full controls above are implemented, independently tested, and reviewed.
