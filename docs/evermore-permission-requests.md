# EVERMORE permission-request metadata

Migration: `20261226000300_create_evermore_permission_requests.sql`

This additive table is a technical foundation for recording a user's request or withdrawal for a specific permission scope. It is **not** a legal consent record, identity check, proof of estate authority, or approval to use any photo, voice, video, likeness, or AI derivative.

## Stored fields

- The signed-in account owner.
- Optional link to one of that owner's written memory collections.
- Permission scope: photo/likeness, voice, video, AI derivative, or public sharing.
- Whether the person is living, deceased, unknown, or not applicable.
- The requester's stated role (self, subject, estate representative, authorized representative, other).
- The exact policy version the requester says they reviewed.
- Submission and withdrawal timestamps and status.

No files, recordings, identity documents, evidence, free-text claims, or media are stored.

## Access rules

- RLS is enabled.
- Owners can read only their own request rows.
- Owners can insert only a submitted request under their own account.
- Owners can change only the status and withdrawal timestamp, and only from submitted to withdrawn.
- Owners cannot delete or self-approve a request.
- The migration creates no public, anonymous, or browser-side reviewer access.
- A future trusted review service would need a separate privileged server-side workflow and audit trail. No such reviewer service exists yet.

## Release limitation

No public intake UI is connected to this table. Do not enable media uploads or AI processing based on the presence of this schema. Before launch, add a human review process, verified authority evidence handling, policy publication, withdrawal and retention procedures, and independent security tests.
