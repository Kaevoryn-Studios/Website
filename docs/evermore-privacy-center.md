# EVERMORE privacy and safety readiness

## What the live text Vault currently does

The Vault stores only written collections and memories in the active Infinity Accounts Supabase project. The tables use row-level security and owner checks. Signed-in owners can create, read, update, and delete their own written records. Deleting a collection cascades to its child memories.

The Vault page includes a Privacy & Safety Center that explains the current scope in plain language. It is a transparency notice, not a complete privacy policy, legal advice, or a guarantee that every operational control is finished.

## Current boundaries

- No photo, voice, or video upload UI or upload request.
- The reserved `evermore-private` Storage bucket remains private and has no access policies.
- No AI processing or voice/likeness generation.
- Written records can be exported to a local JSON backup by the signed-in owner.
- Individual memories and collections can be deleted in the Vault.
- The older, inactive Vault backend has not been inspected or migrated.

## Before accepting any media

Do not enable uploads until all items below are designed, implemented, reviewed, and tested:

1. A clear, published privacy notice naming the data controller, purpose, processors, storage region, retention periods, deletion timing, and contact route.
2. Separate, versioned permissions for photo/likeness, voice, video, AI-generated derivatives, and any public sharing.
3. A reliable record of the person granting permission, their authority, the exact policy version, timestamp, and evidence needed for review. A browser checkbox alone is not proof of legal authority.
4. A human authorization review and approval gate before any media can be retrieved by an AI service.
5. Owner-scoped Storage RLS policies and server-validated object paths; no browser-trusted owner IDs.
6. Malware scanning, file-signature validation, file-size limits, rate limiting, and privileged-access audit logs.
7. Authenticated retrieval or short-lived signed URLs, plus a tested deletion path for originals, derivatives, and backups.
8. A documented withdrawal process and retention/deletion schedule, including any legally required exceptions.
9. A safe process for deceased-person requests that verifies appropriate estate, rights-holder, or legally authorized representative authority.
10. Clear AI labeling: generated speech or imagery must never be represented as the loved one's actual thoughts, new messages, consciousness, or physical return.

## Release gate

The public intake must continue to say **Not accepting uploads yet**. The media bucket must remain inaccessible. The text Vault must not imply that its current acknowledgements are a legal consent record or that media authorization review is available.
