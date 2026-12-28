# EVERMORE Step 4 — Cross-account privacy guardrails

**Status:** Static repository checks added to CI. Live two-account integration testing remains an explicit release gate.

## What this step protects

This milestone adds a repeatable CI contract for the boundaries between unrelated accounts:

- Text Memory Vault collections and memories remain scoped to the authenticated owner, including collection relationships.
- Private Family Tree records remain account-private.
- Shared album access distinguishes owners, viewers, and contributors. Pending contributions are visible only to their author and the album owner; contributors cannot choose another author or approve their own submissions.
- Invitation emails and bearer tokens remain inaccessible through direct browser table access.
- Media reservation checks require explicit asset-specific authorization, the matching owner and permission request, current family membership, and a permission request that has not been withdrawn.
- The reservation Edge Function derives the actor from a verified bearer token rather than trusting a client-supplied user ID.
- The reservation response still does not issue an upload URL.

## What this step does not claim

The CI test statically inspects migration and Edge Function source. It does **not** create test accounts, simulate authenticated database sessions, or prove that every deployed policy behaves correctly under live concurrent requests. It is not a penetration test or security certification. No database schema, production data, Storage policy, upload route, or paid service is changed by this milestone.

## Required live acceptance test before media can ever be enabled

Use two unrelated test accounts (A and B) and two unrelated families (Family A and Family B), with no shared memberships unless a test explicitly creates one.

1. Account A can read and change its own text Vault and Family Tree records.
2. Account B cannot read, update, delete, or reassign Account A's private records, even when given their UUIDs.
3. A viewer can read approved shared-album entries but cannot submit, edit, review, or manage members.
4. A contributor can submit a pending entry as themselves, but cannot self-approve it or submit under another author ID.
5. A pending entry is not visible to unrelated members; it is visible to its author and the album owner only.
6. An invitation accepted by Account B fails if the invitation email belongs to Account A; expired, revoked, and already-used invitations fail.
7. A member removed from a family immediately loses access on the next server request.
8. A user who knows another asset UUID, object path, owner ID, or family ID cannot reserve or retrieve that asset.
9. A reservation fails when asset-specific authorization is absent, belongs to another actor/family, is revoked, or references a withdrawn/mismatched permission request.
10. A valid reservation remains only a reservation: no upload URL, object write, download URL, or media bytes are accepted.

Record results without using real family media or personal data. Until these live tests, scanning, human release, deletion, and independent review are complete, **real media intake and retrieval remain disabled**.
