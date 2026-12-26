# EVERMORE permission-request metadata

Migration: `20261226000300_create_evermore_permission_requests.sql`

This additive table records a user's request or withdrawal for a specific permission scope. It is **not** a legal consent record, identity check, proof of estate authority, or approval to use any photo, voice, video, likeness, or AI derivative.

## Stored fields
- Signed-in account owner and optional link to one of that owner's written collections.
- Permission scope: photo/likeness, voice, video, AI derivative, or public sharing.
- Subject status and requester's stated role.
- Policy version and submission/withdrawal timestamps.

No files, recordings, identity documents, evidence, or free-text claims are stored.

## Access rules
- RLS is enabled; owners can read only their own rows.
- Owners can insert only submitted requests under their own account.
- Owners can update only status and withdrawal timestamp, and only from submitted to withdrawn.
- Owners cannot delete or self-approve requests.
- No anonymous access or browser-side reviewer access is created.
- A trusted review service, evidence handling, and audit trail do not exist yet.

## Release limitation
No public intake UI is connected to this table. Do not enable media uploads or AI processing based on this schema. Before launch, add human review, verified authority evidence handling, published privacy terms, withdrawal and retention procedures, and independent security tests.
