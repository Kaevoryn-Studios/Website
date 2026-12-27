# EVERMORE private-media security — Step 2 audit

Date: 2026-12-27  
Status: **Fail-closed foundation verified; secure media intake is not implemented and must remain disabled.**

## Scope

This is the Step 2 security gate for family photos, audio, and video. It records the live Supabase configuration checked for the EVERMORE project and defines the controls required before any media can enter the system.

Project: \`Infinity Accounts\`  
Project ref: \`pbapbzmkzfvjqcpdjhnq\`  
Region: \`us-east-1\`  
Database: PostgreSQL 17

## Live configuration observed

The following were read from the connected project on 2026-12-27:

| Control | Observed state | Assessment |
|---|---|---|
| \`evermore-private\` bucket | Private (\`public = false\`) | Pass |
| Bucket maximum object size | 20 MiB | Configured limit, not a complete upload safeguard |
| Bucket MIME allowlist | JPEG, PNG, WebP, MP3, WAV, MP4 audio, M4A, MP4 video, QuickTime video | Configured allowlist; content signatures still need validation |
| Objects in bucket | 0 | Pass; no family media is stored |
| Policies on \`storage.objects\` | 0 | Fail-closed; no browser upload, listing, read, update, or delete permission has been granted |
| Private media registry tables | Both have RLS enabled | Pass as a baseline |
| Direct table privileges for \`anon\` / \`authenticated\` | None on either private media table | Pass |
| Usage on \`private\` schema | \`authenticated\` has USAGE; \`anon\` does not | Hardening item: revoke unnecessary client schema usage |
| Supabase Edge Functions | None deployed | No upload/scanning service exists |
| Security Advisor | Leaked-password protection disabled | Open account-security warning; current Free plan limitation |

The two private tables are \`private.evermore_media_assets\` and \`private.evermore_media_asset_events\`. Their RLS is enabled, and the only direct table ACL observed is for the database owner. No policies exist on \`storage.objects\`, so Storage operations remain denied by default.

## What this means

- A private bucket is not sufficient by itself. Storage access is governed by policies on \`storage.objects\`.
- No Storage policies means no client upload or download path is currently authorized. This is intentional.
- The 20 MiB cap and MIME allowlist are useful defense-in-depth controls, not proof that a file is safe.
- There is no deployed Edge Function, malware scanner, quarantine workflow, signed retrieval service, or media-review pipeline.
- The current configuration is a private registry foundation, not a functioning secure-media product.
- The public website must not add an active file-upload control, direct Storage SDK upload, public URL, or signed URL until the complete pipeline has passed its tests.

## Required architecture before enabling uploads

1. **Authorization before upload**
   - Authenticate the account and verify active family membership, asset-specific purpose, and current permission state on the server.
   - Do not trust client-supplied owner IDs, family IDs, roles, or editable user metadata.
   - Create a one-time, short-lived upload reservation bound to one user, one family, one object key, one size limit, and one declared media type.
   - Deny stale, withdrawn, expired, disputed, or ambiguous permissions.

2. **Quarantine and validation**
   - Upload only into a private quarantine location that cannot be read by family clients.
   - Enforce size limits server-side and verify file signatures/magic bytes; do not trust filename extensions or browser MIME headers.
   - Use a maintained malware-scanning service with documented data-processing terms. Fail closed on timeout, error, unknown verdict, or scanner unavailability.
   - Reject malformed, encrypted/unsupported, polyglot, and disallowed files. Do not transform or preview untrusted content before validation.

3. **Review and controlled release**
   - Record immutable audit events for reservation, upload, scan result, human review, release, access, withdrawal, and deletion.
   - Require an explicit review decision before an object can move from quarantine to approved private storage.
   - Enforce family membership and asset-specific authorization for every read, list, delete, and signed-URL request.
   - Generate short-lived signed URLs only after a fresh server-side authorization check. Never persist or cache signed URLs in service workers, analytics, or public pages.

4. **Lifecycle and incident controls**
   - Implement retention, withdrawal, verified deletion, derivative cleanup, backup expiry, legal hold, incident response, and restore tests.
   - Define object naming and metadata so private paths do not expose names, dates of birth, or sensitive family details.
   - Add rate limits, abuse monitoring, storage quotas, audit alerting, and operational ownership.
   - Review vendor/subprocessor handling, residency, encryption, privacy notices, and applicable legal obligations.

5. **Independent verification**
   - Test with at least two unrelated accounts and two unrelated family spaces.
   - Prove cross-family reads, lists, overwrites, moves, deletes, and signed-URL creation are denied.
   - Prove revoked members, withdrawn permissions, expired reservations, scanner errors, and audit failures fail closed.
   - Verify signed URLs expire and that deletion/rename invalidates access as designed.
   - Run automated security checks and obtain an independent review before any public media pilot.

## Current hardening items

- Revoke unnecessary \`USAGE\` on the \`private\` schema from \`authenticated\`; keep private tables and Storage policies closed until a reviewed server-side design is ready.
- Resolve leaked-password protection without silently upgrading the Supabase plan. Do not incur a paid charge without explicit owner approval.
- Verify account MFA, email recovery, session controls, and rate limits as part of the account-security gate.
- Generate and commit a reviewed Supabase migration through the supported CLI workflow before making persistent schema changes. Do not leave undocumented SQL drift.

## Verification artifact

Run \`docs/sql/evermore-private-media-preflight.sql\` against the connected Supabase project. It is read-only and reports whether the private bucket, empty object store, absent Storage policies, private-table RLS, and client table grants still match this fail-closed baseline.

## Release decision

**NO-GO for uploads or media processing.** Keep upload controls, Storage policies, upload functions, public media URLs, voice cloning, likeness generation, and automated media experiences disabled. Step 2 is not complete until the full authorization, quarantine, scanning, review, retrieval, lifecycle, and independent-test gates above are implemented and verified.

A passing static-site build or a passing preflight query is not a security certification.
