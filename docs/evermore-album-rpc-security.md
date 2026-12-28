# EVERMORE shared-album RPC security review

Nine privileged shared-album RPC implementations have been moved from the exposed `public` API schema into the non-exposed `private` schema. Their existing function bodies are preserved exactly, including authentication, owner/invitee checks, and fixed search paths. Stable public RPC names and argument signatures are recreated as `SECURITY INVOKER` wrappers.

The split addresses Supabase's generic warning about authenticated users executing SECURITY DEFINER functions in the exposed schema without removing the legitimate album-sharing features.

## Access model
- Public wrappers: EXECUTE granted to authenticated only; revoked from PUBLIC and anon.
- Private implementations: called by those wrappers; schema usage and function execution granted to authenticated; no anon grants.
- Private implementations retain their original SECURITY DEFINER code and explicit checks.
- Invitation acceptance checks that the signed-in account email matches the invitation email.
- Listing invitations/members and member changes remain album-owner-only.
- Reviewing shared entries remains owner-only and only applies to pending entries.

## Invitation-table advisor finding

The `public.evermore_shared_album_invitations` table intentionally has RLS enabled and no direct row policies. The base migration revokes all table privileges from both `anon` and `authenticated`; the browser-facing access path is the checked RPC wrapper set only. Do not add a broad SELECT/INSERT/UPDATE/DELETE policy to silence the generic `rls_enabled_no_policy` informational finding. That would weaken the intended boundary and expose invitation emails or bearer tokens.

The CI contract checks now guard the migration's no-direct-grants/no-direct-policy design and the key owner, invitee-email, and expiry checks.

## Live database spot-check (2026-12-28)

A read-only check of the connected Supabase project confirmed:
- RLS is enabled on the invitation table and no policies exist.
- `anon` and `authenticated` have no table SELECT privilege; the only non-owner table grants observed belong to `service_role`.
- The five invitation public wrappers checked are SECURITY INVOKER, executable by `authenticated`, and not executable by `anon`.
- Their corresponding private implementations are SECURITY DEFINER with a fixed `pg_catalog, public, auth` search path; each checks `auth.uid()` and applies owner/invitee authorization within its function body.
- The `private` schema is not usable by `anon`; authenticated access is limited by explicit function grants.

This is a targeted database spot-check, not a complete penetration test or production security certification. The informational advisor item is expected for this intentionally policy-free table.

## Other advisor findings
- The private media registry has RLS enabled and no policies or client grants by design; it is server-only and fail-closed.
- Leaked-password protection remains disabled in Auth. It requires a separate Auth configuration change and verification; this migration does not change account security settings.

No media upload, signed URL issuance, malware scanning, transcription, voice cloning, likeness generation, or memorial generation is enabled by this change.
