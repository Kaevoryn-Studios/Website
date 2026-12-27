# EVERMORE — family and asset authorization contract

Date: 2026-12-27  
Status: **Design and verification contract; no media authorization endpoint is enabled.**

## Purpose

Define the authorization boundary that must exist before family media can be uploaded, listed, viewed, shared, or deleted. This document deliberately does not enable Storage access, create upload reservations, or authorize any existing media.

## Live database facts reviewed

The connected Supabase project currently has:

- RLS enabled on `public.families`, `public.family_members`, and the private media registry tables.
- A family membership read policy that checks membership through `private.is_infinity_family_member(...)`.
- A family-owner policy that permits an owner to insert rows into `public.family_members`. This is a membership-management capability, not proof of consent or legal authority.
- A private media asset registry with `owner_id` and `permission_request_id`, but no family identifier or asset-to-family authorization relation.
- No direct `anon` or `authenticated` table privileges on `private.evermore_media_assets` or `private.evermore_media_asset_events`.
- No deployed upload, scanning, or signed-retrieval Edge Function. The private Storage bucket remains empty and has no browser object policies.

The existing family membership model is therefore not sufficient to authorize media access. A member, invitee, album viewer, or family owner must not automatically gain access to every media asset.

## Required authorization decision

Every media operation must be denied unless all relevant checks pass at the server at the time of the operation:

1. **Authenticated actor:** resolve the actor from a verified Supabase access token on the server. Never accept a caller-supplied actor ID as identity.
2. **Current family membership:** confirm the actor is an active member of the exact family. Re-check membership on every operation; do not rely on stale JWT metadata or cached membership.
3. **Asset ownership and relationship:** resolve the asset from the server-side registry. Do not accept a client-supplied object path, owner ID, bucket, or family relationship as authoritative.
4. **Asset-specific authorization:** require an explicit, server-managed authorization record linking that exact asset, family, permission request, purpose, and authorized scope. Family membership and shared-album roles alone do not satisfy this check.
5. **Permission state:** deny if the related request is withdrawn, disputed, declined, incomplete, or otherwise stale. A submitted request is not consent.
6. **Authority review:** a reviewer decision of `approved_limited` is not proof of legal identity, estate authority, consent, or permission to process media. Keep those decisions separate and require a documented, purpose-specific authority review before any processing.
7. **Lifecycle state:** deny access unless the asset is in the exact approved lifecycle state, the scan result is clean, human review is complete, and retention has not expired.
8. **Audit integrity:** write the required audit event as part of the same controlled operation. If the audit write fails, fail closed.
9. **Least-privilege result:** list only assets the actor is authorized to see. Never return registry rows, private object paths, or broad signed URLs to an unauthorized caller.

## Required server API contract

The future server layer must expose narrowly scoped operations, not a generic table or Storage proxy:

- Create a one-time upload reservation only after all authorization checks pass. Bind it to one authenticated actor, one family, one asset, one generated object key, one declared type, one byte limit, and a short expiry.
- Complete upload only against the reservation and quarantine object key. A reservation is single-use and cannot be replayed, moved, or used for overwrite.
- Record signature detection and malware scan outcomes from a trusted scanner integration. Unknown, timed-out, failed, or unavailable scanner results are denial states.
- Request human review only after validation. A reviewer decision must be purpose-limited and must not silently grant voice, likeness, AI derivative, or public-sharing permissions.
- Retrieve or list an asset only after a fresh membership, asset-scope, permission, lifecycle, retention, and audit check. Signed URLs, if eventually used, must be short-lived and generated only after this check.
- Withdraw or revoke authorization immediately. Re-check on every new operation; do not assume previously issued URLs can be recalled.
- Delete the object, derivatives, registry references, and scheduled copies through a controlled deletion workflow; record the outcome and backup-expiry plan.

## Database design requirements before implementation

The next schema change must introduce a server-only asset-to-family authorization relation. It must:

- Link an exact media asset, family, permission request, purpose/scope, authorization status, reviewer/authorizer, and timestamps.
- Enforce that the permission request belongs to the same asset owner; reject mismatched asset/request/family relationships.
- Default to pending/denied. No browser role may insert, update, delete, or read these authorization records.
- Prevent clients from changing authorization status, scope, reviewer identity, or approval timestamps.
- Require an explicit revocation timestamp for revoked records and prevent reactivation by browser clients.
- Keep RLS enabled and revoke all direct table privileges from `PUBLIC`, `anon`, and `authenticated`.
- Expose only a narrow server-side decision function with a fixed search path, explicit actor checks, bounded arguments, and execute permission limited to the trusted server role.
- Re-check current family membership and current permission state inside the same controlled server operation. Do not infer media access from `family_members` alone.
- Keep the `private` schema usage required by existing shared-album RPC wrappers until those dependencies are deliberately redesigned and tested. A blanket schema revoke would break existing wrappers.

## Required negative tests

Before any upload or retrieval route is enabled, prove all of these are denied:

- Authenticated user who is not a member of the target family.
- Current family member with no asset-specific authorization.
- Member of a different family, even if they know an asset UUID or object path.
- User who supplies another person's actor ID, owner ID, family ID, permission ID, or object key.
- Revoked or removed family member, including after a prior successful request.
- Withdrawn permission request or authorization record.
- Invitation recipient who has not accepted the invitation.
- Album viewer/contributor who has no separate media authorization.
- Expired, replayed, mismatched, or already-consumed upload reservation.
- Asset with pending, failed, unknown, or infected scan status.
- Asset without completed human review or with expired retention.
- Any request where audit persistence fails.
- Attempt to enumerate asset IDs, paths, metadata, or signed URLs across family boundaries.

Positive tests must use two unrelated accounts and two unrelated families, with separate assets and explicit authorization for only one actor/family/scope. Verify the authorized request succeeds while every neighboring cross-account request fails.

## Release decision

**NO-GO for media uploads, media listing, downloads, signed URLs, voice/likeness processing, and family-wide media sharing.** This milestone records the authorization contract and a repeatable read-only database inspection. It does not create an upload path or prove that the future server implementation is complete.
