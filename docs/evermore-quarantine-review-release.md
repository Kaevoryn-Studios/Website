# EVERMORE quarantine, scanning, human review, and release contract

**Status: design contract only — uploads remain disabled.**

This document defines the next private-media gate. It does not deploy a scanner, create an upload URL, change Storage policies, or authorize media processing.

## Non-negotiable pipeline

1. **Reservation:** a confirmed account receives a short-lived, one-time reservation only after the server verifies current family membership, asset-specific authorization, and a live permission request.
2. **Quarantine intake:** only a future server-controlled intake service may accept bytes. The destination must be a private quarantine location, never a public bucket or user-selected path. The client must not choose bucket, object path, owner, family, detected MIME, scan status, or lifecycle state.
3. **Byte validation:** stream with a strict byte ceiling; calculate SHA-256 while streaming; compare file signature (magic bytes) to an explicit allowlist; reject extension/MIME/signature mismatches, truncated files, malformed containers, polyglots, unsupported codecs, decompression bombs, and parser timeouts. Client-provided MIME is advisory only.
4. **Malware scanning:** submit the quarantined object to a contracted scanner using an isolated service identity. A clean verdict must be bound to the exact object digest, scanner engine/version, signature database version, scan timestamp, and policy version. A result for a different digest is invalid.
5. **Fail closed:** scanner timeout, outage, malformed response, unknown verdict, unsupported format, missing digest, stale signature database, or scanner integration error means the object stays quarantined and cannot be reviewed for release or served. Never convert an error into a clean verdict.
6. **Human review:** a separate authorized reviewer examines the media and provenance/permission evidence. Review is not a substitute for subject consent, legal authority, or asset-specific permission. Reviewer identity, decision, scope, reason, evidence references, and timestamp must be recorded. A reviewer cannot approve their own authorization or bypass a revoked permission.
7. **Release:** release is a server-side state transition only when byte validation passed, a current clean scan matches the exact digest, required human review is approved, authorization is still active, permission is not withdrawn, and current family membership is rechecked. Recheck every condition at release time.
8. **Access:** every view/download/list/derivative request must recheck the caller's current authorization. Any signed URL, if ever introduced, must be narrowly scoped, short-lived, uncacheable, and never exposed before release. Never expose quarantine paths.
9. **Withdrawal and deletion:** withdrawal immediately blocks new access and release. Delete originals, quarantine copies, derivatives, thumbnails, exports, caches, and downstream copies according to a documented schedule; record completion and backup-expiry evidence. Legal holds must be explicit and access-controlled.
10. **Audit and incident response:** append-only audit events must cover reservation, intake, digest, validation, scan submission/result, reviewer decision, release, access grant, withdrawal, deletion, and failures. Alert on repeated failures, cross-family denials, scanner outages, and audit-write failure. If audit recording fails, fail closed.

## Required lifecycle states

`intake_disabled` → `reserved` → `quarantined` → `validating` → `scan_pending` → `scan_clean` → `review_pending` → `review_approved` → `released`

Terminal or blocking states include `rejected`, `scan_failed`, `review_declined`, `withdrawn`, `deletion_pending`, and `deleted`. A retry must create a new auditable attempt; it must not overwrite a previous verdict. State changes must be server-only and monotonic except for an explicitly audited re-review flow. No browser role may write lifecycle or scan fields.

## Scanner vendor acceptance gate

No provider is selected or configured yet. Before integration, record and approve:
- provider legal entity, data-processing terms, retention and deletion commitments, subprocessors, processing region, breach notice terms, and whether samples may be retained or used for model training;
- supported media formats and maximum size; archive/container handling; encrypted-file behavior; false-positive and false-negative disclosures;
- API authentication, transport security, request/response schemas, idempotency, rate limits, timeouts, retry policy, service availability, and incident contacts;
- engine and signature-version metadata, digest binding, signed/verifiable results, and a way to independently validate verdict authenticity;
- a safe test corpus and adversarial fixtures, including known clean files, malware test samples in an isolated test environment, malformed/truncated files, MIME spoofing, polyglots, oversized inputs, and scanner outage simulations.

Do not send family media to a trial/free scanner or a third party until the data terms and user-facing disclosures are approved. No vendor credentials or secrets belong in GitHub or browser code.

## Release-blocking security tests

- User A cannot reserve, upload, review, release, list, or retrieve User B's asset, even if both belong to a family.
- Family membership removal and permission withdrawal immediately block new reservations and release.
- Owner, reviewer, and uploader separation is enforced where policy requires it; self-approval is denied.
- Replayed, expired, consumed, revoked, or digest-mismatched reservations fail.
- Signature/MIME/size mismatch, malformed media, scanner outage, timeout, unknown verdict, stale signatures, and audit failure all remain quarantined.
- A clean scan for digest X cannot release digest Y.
- Review approval cannot override a withdrawn permission or failed scan.
- No object is publicly readable; no browser role has direct Storage or private-registry access.
- Signed URL expiry, cache behavior, deletion, derivative cleanup, backup expiry, and restore behavior are verified.
- Logs and error responses never leak object paths, reservation tokens, media bytes, or service-role credentials.

## Current verified boundary

The current implementation has a private media registry, append-only asset event log, private per-asset authorization and reservation tables, and a JWT-protected reservation Edge Function. The reservation function returns a one-time token and reservation metadata only; it does **not** accept bytes or issue a Storage upload URL.

The private bucket must remain empty, with no `storage.objects` policies, until the scanner, quarantine, review, release, retrieval, withdrawal, and deletion gates above are implemented and independently tested. This design document is not a production security certification.
