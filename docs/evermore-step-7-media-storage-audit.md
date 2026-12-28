# EVERMORE Step 7 — Media Reservation and Storage Security Audit

**Audit date:** 2026-12-27  
**Environment:** Production Supabase project, read-only inspection only  
**Repository base:** `bf249b7e00f38a07e0336edb73a1de4d4e66b57b`

## Scope and safety

This review inspected the active EVERMORE Edge Function, its database reservation RPCs, the private Storage bucket, Storage RLS policies, and the GitHub main-branch protection status. All database queries were read-only. No database, Auth, Storage, Edge Function, GitHub settings, or production records were changed.

No media bytes were uploaded. The bucket currently contains zero objects. No paid services or upgrades were introduced.

## Findings

### 1. Active Edge Function is reservation-only

Supabase lists one active project Edge Function for EVERMORE:

- `evermore-media-reservation`, version 3
- `verify_jwt = true`
- Status: ACTIVE

The deployed source was inspected. It:

- Allows the configured Kaevoryn GitHub Pages origin.
- Accepts POST and OPTIONS only.
- Requires JSON and a bearer token.
- Verifies the token with Supabase Auth `getUser`.
- Requires a confirmed email.
- Streams and caps the request body at 2,048 bytes before JSON parsing.
- Accepts exactly one field, a UUID `asset_id`.
- Derives the actor ID from the verified Auth user, not from request JSON.
- Generates a random reservation token and sends only its SHA-256 hash to the database.
- Returns `upload_url_created: false`; no signed upload URL is created.

**Result:** The deployed endpoint is a reservation endpoint, not a media upload endpoint.

### 2. Database reservation RPC is server-only

Read-only catalog inspection found:

- `private.evermore_create_media_upload_reservation(uuid,uuid,text)` is SECURITY DEFINER with an empty search path.
- Only `service_role` can execute the private function; `anon` and `authenticated` cannot.
- `public.evermore_create_media_upload_reservation(uuid,uuid,text)` is SECURITY INVOKER and likewise executable only by `service_role`.
- The private implementation checks the verified actor against family membership, per-asset authorization, permission scope, owner relationships, and withdrawal/revocation state.
- It locks the asset row, enforces one active reservation per asset, and gives the reservation a ten-minute expiry.
- The audit event is recorded in the same database transaction.
- The database stores the token hash, not the raw reservation token.

**Result:** The reservation RPC is not directly callable by browser roles and enforces authorization again inside the database.

### 3. Private Storage bucket remains closed

Read-only inspection of Storage found:

- Bucket `evermore-private` exists and is configured as **private** (`public = false`).
- The configured maximum file size is 20 MiB and MIME types are allowlisted. These settings are not an upload authorization mechanism.
- RLS is enabled on `storage.objects` and `storage.buckets`.
- No Storage policies exist on either table.
- The bucket currently contains **zero objects**.
- Although the database roles have table-level grants, the absence of applicable RLS policies means ordinary `anon` and `authenticated` requests have no row access through these tables. The service role is privileged and must remain server-side.

**Result:** The private bucket is provisioned but no browser upload/read policy is enabled. Do not add Storage policies until the complete quarantine, scanning, human review, permission recheck, controlled release, withdrawal, deletion, and audit pipeline is implemented and tested.

### 4. Repository branch protection is not enabled

GitHub's branch metadata reports `main` as unprotected (`protected = false`). This is not an application-data exposure, but it means GitHub is not enforcing branch protection or required status checks at the branch level.

**Recommended follow-up:** Enable a main-branch ruleset requiring pull requests and the existing website smoke-check jobs before merge. This setting was not changed during this audit because repository administration controls were not available through this workflow.

### 5. Existing Supabase Auth warning remains

The Supabase Security Advisor still reports leaked-password protection disabled. This is a plan-limited Auth feature and was not enabled or upgraded during this $0/month audit. It is a hardening recommendation, not evidence that an account password has been compromised.

## Verification limits

- These are database catalog and configuration checks, not a live authenticated browser upload/download penetration test.
- No actual upload was attempted; the feature remains disabled.
- The two-account isolation test is still pending until a non-production environment and two separate test identities are available.
- The Supabase Data API exposed-schema setting for the `private` schema still requires the dashboard check documented in Step 6.
- GitHub branch protection needs an authorized repository administrator to configure.

## Next safe actions

1. Keep media upload and retrieval disabled.
2. Have a repository administrator configure main-branch protection and required checks.
3. Confirm the `private` schema is not exposed in Supabase Project → Integrations → Data API → Exposed schemas.
4. Complete two-account isolation tests only in an isolated non-production environment.
5. Before any future media intake launch, implement and independently verify the full quarantine and controlled-release pipeline.

## References

- [Supabase: Securing your API](https://supabase.com/docs/guides/api/securing-your-api)
- [Supabase: Storage access control](https://supabase.com/docs/guides/storage/security/access-control)
- [Supabase: Password security](https://supabase.com/docs/guides/auth/password-security)
- [GitHub: About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)
