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

## Other advisor findings
- The private media registry has RLS enabled and no policies or client grants by design; it is server-only and fail-closed.
- Shared album invitations have no direct row policies; access remains through the checked RPCs.
- Leaked-password protection remains disabled in Auth. It requires a separate Auth configuration change and verification; this migration does not change account security settings.

No media upload, signed URL issuance, malware scanning, transcription, voice cloning, likeness generation, or memorial generation is enabled by this change.
