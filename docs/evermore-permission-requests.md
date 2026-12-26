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


## Permission Center (December 2026)

- `evermore-permission-center.html` is the signed-in owner interface for recording separate requests for private family archiving, photo/likeness, voice, video, AI derivatives, private family sharing, and public/promotional sharing.
- Each selected purpose creates a separate row in `public.evermore_permission_requests`. The owner can withdraw an individual submitted request; owners cannot delete requests or mark them approved.
- Added `subject_label` (short label only), `authority_reference` (a pointer to a document held elsewhere, not proof), `review_status`, and `reviewed_at`.
- `review_status` defaults to `not_reviewed` and is not writable by authenticated browser clients. A reviewer queue is not connected yet; the UI explicitly says no approval is granted.
- The migration expands allowed scopes to `family_archive` and `family_sharing` while preserving separate image, voice, video, AI, and public-sharing requests.
- No media, identity papers, estate documents, or evidence files are uploaded or stored. No AI processing is enabled.
- Withdrawal records a state change only. It does not delete source media or automatically stop any separate downstream service.


## Human Review Console (December 2026)

- `evermore-human-review-console.html` is a restricted staff workspace; it is not linked as a general public navigation item.
- Access is granted only by a trusted administrator setting `app_metadata.evermore_reviewer=true` for an individually verified account. The user-facing app cannot self-assign this role. Never use editable `user_metadata` for authorization.
- Reviewer access to request rows and audit events is enforced by RLS. The private decision function checks both `auth.uid()` and the server-managed app_metadata claim.
- A public-schema SECURITY INVOKER wrapper is the only RPC entry point; it calls a private-schema SECURITY DEFINER function with a fixed empty search_path. The private function performs the decision and audit insert atomically.
- Decisions are limited to `needs_information`, `approved_limited`, and `declined`. A limited approval is a review outcome only; it does not authorize uploads, voice cloning, likeness generation, AI conversations, or downstream processing.
- Review events record reviewer ID, request ID, decision, timestamp, and optional short internal note. No media or identity documents are stored.
- No reviewer has been provisioned by this release. Before granting a role, verify the person's identity, responsibilities, conflict-of-interest controls, and training. After changing app_metadata, require sign-out/sign-in so the JWT claim refreshes.
