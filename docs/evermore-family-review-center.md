# EVERMORE family review and legacy access controls

## What this release adds

- Contributor-written shared-album entries are submitted as pending by default.
- Pending and declined entries are visible only to the author and album owner.
- Album owners can approve or decline pending entries in `evermore-family-review.html`.
- Only approved entries are visible to other album members.
- Owners can list joined members, change viewer/contributor roles, and remove membership.
- The existing invitation review/revocation tools remain in Shared Family Albums.

## Database safeguards

The migration `20261226000500_evermore_family_review_and_legacy_controls.sql` adds review metadata and owner-only RPCs. RLS controls row visibility. Column-level grants prevent authenticated clients from inserting an already-approved entry or directly changing review status. Only the owner review RPC can approve or decline.

Member listing, role changes, and removal are owner-only security-definer RPCs. The owner cannot remove or demote themselves through these functions. Removing a member revokes their access to that album; it does not delete their Kaevoryn Account or personal Memory Vault.

## Current limitations

- This is moderation of shared written memories, not legal consent or identity verification.
- No trusted-contact, beneficiary, estate transfer, account handoff, or account-wide deletion workflow is provided.
- No photos, voice recordings, video, likeness generation, AI processing, public links, or media storage access is enabled.
- The owner can delete the shared album using the existing album controls. Account deletion must use a separately verified account process.

## Owner workflow

1. Sign in with the Kaevoryn Account that owns a shared album.
2. Open Family Review Center.
3. Approve or decline pending entries.
4. Change a member's role or remove access when needed.
5. Use Shared Family Albums to create and revoke invitations.
