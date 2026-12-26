# EVERMORE shared family albums and Legacy Access

## Scope
This migration adds shared written-memory albums, separate from existing owner-only personal collections. It does not copy or expose private collections.

## Invitation flow
- An album owner creates an invitation for a specific email and chooses viewer or contributor.
- The database creates a random UUID invitation code valid for seven days.
- The owner shares the code privately outside the site; this feature does not send email.
- The recipient signs in to the same Kaevoryn Account with the exact invited email and submits the code.
- The database checks account email, expiry, one-time pending status, then adds membership and marks the invitation accepted.
- Only the owner can create or revoke pending invitations. Invitation rows have no direct API grants or RLS access.

## Roles
- Owner: manages the album, invitations, and all entries.
- Contributor: reads and adds written entries; can edit or delete their own entries.
- Viewer: read-only access.
- Membership cannot be changed through direct table writes; the acceptance RPC is the membership insertion path.

## Privacy boundaries
- Album membership never grants access to private personal collections.
- Album entries are written text only. No media, voice, likeness, or AI processing is enabled.
- No public album links or anonymous access are created.
- Invitation codes are bearer secrets, bound to the invited email, expire after seven days, and can be used once.
- This is not estate/beneficiary transfer, trusted-contact service, or full-account deletion.
- The private media bucket remains closed with no Storage access policies.

## Owner invitation management
- Album owners can review invitation email, role, status, and expiry through a protected RPC.
- Owners can revoke pending invitations; invitation tokens are not returned by the listing function.
- Accepted and revoked invitations remain as minimal audit records until the album is deleted.

## Operational limitations
- Invitation codes are displayed for manual sharing; no email provider is wired up.
- Email confirmation and account recovery depend on existing Supabase Auth email configuration.
- Treat this as an early feature until multi-account browser tests and a privacy/security review are complete.

## Owner review workflow

New shared written-memory entries are created with a `pending` review state. Album owners can approve an entry for viewer access or request changes. Viewer-role members can read approved entries only; owners and contributors can see the review queue. Contributors cannot approve their own entries. The owner-only `evermore_review_shared_album_entry` RPC performs review decisions. This is a moderation workflow, not a legal consent or identity-verification system.
