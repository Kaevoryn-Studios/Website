# EVERMORE media reservation service

This milestone adds a server-only authorization ledger, a one-time reservation record, and an authenticated Edge Function that can issue a ten-minute reservation token only after a separate per-asset authorization exists.

## Important boundary

**This is not an upload feature.** The Edge Function does not create a Storage signed upload URL, does not write an object, does not list or retrieve media, and does not process voice, video, likeness, or AI derivatives. The private bucket remains private and unchanged.

## Authorization gates

The database RPC rechecks all of the following in one transaction:

- the verified actor is still a member of the exact family;
- a server-managed authorization row exists for this exact asset and family;
- that row names this actor, is authorized, has not been revoked, and matches the permission request's exact scope;
- the asset owner and permission-request owner match;
- the permission request has not been withdrawn;
- the asset is still in `intake_disabled` state;
- no unexpired reservation already exists.

The authorization table has no direct privileges for `anon` or `authenticated`. Only trusted server-side administration can create or change authorization rows. Family membership, invitations, and `approved_limited` reviewer decisions do not create an authorization.

## Reservation behavior

- The Edge Function verifies the bearer token with Supabase Auth and requires a confirmed email.
- The actor ID is derived from the verified token, never accepted from the request body.
- The client sends only `asset_id`.
- A cryptographically random 256-bit reservation token is returned once; only its SHA-256 hash is stored.
- The database sets a ten-minute expiry, one active reservation per asset, updates the asset lifecycle to `awaiting_upload`, and appends an `intake_reserved` audit event.
- Repeated reservation attempts are denied while the first reservation is active.
- No object key, private object path, signed URL, or service-role credential is returned.

## Deployment controls

Deploy the Edge Function with JWT verification enabled. Required Supabase runtime environment variables are `SUPABASE_URL`, `SUPABASE_ANON_KEY`, and `SUPABASE_SERVICE_ROLE_KEY`. The service-role key is used only inside the Edge Function and must never be exposed to browser code.

The function allows browser calls only from `https://kaevoryn-studios.github.io`; native clients without an Origin header can still authenticate with a bearer token. If a different production origin is introduced, update the allowlist deliberately.

## Still required before uploads

1. A trusted, auditable human authorization workflow to create per-asset authorization records.
2. A separate upload-completion endpoint that validates and consumes the reservation token exactly once.
3. A private quarantine bucket, upload size enforcement, file-signature detection, malware scanning, and fail-closed scanner handling.
4. Human content review and controlled release.
5. Fresh authorization on every retrieval, short-lived signed retrieval URLs, revocation handling, deletion/derivative cleanup, retention, and cross-account security tests.
6. Rate limiting and operational monitoring for reservation attempts.

The service cannot issue a reservation for any current asset until an authorized per-asset record is entered by a trusted process. This is intentional fail-closed behavior.
