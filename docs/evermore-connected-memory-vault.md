# EVERMORE Connected Memory Vault — Step 3

Date: 2026-12-28  
Status: **Connected text-record refresh controls implemented; production release gates remain open.**

## What this step delivers

- The signed-in Memory Vault reads collections and written memories from the active Infinity Accounts Supabase project.
- The Vault now shows an explicit cloud-refresh status and a **SYNC NOW** control.
- Sync reloads the current account's collections and memories from Supabase without reloading the page or replacing unsaved form text.
- A successful refresh records a visible local time; a failed refresh is reported as failed and does not replace the displayed records with empty data.
- The control disables while offline and reports when the connection returns.
- Sign-in and successful save/update flows continue to load the latest account-scoped cloud records.
- A static CI contract protects the refresh behavior and verifies that private records are not added to browser storage or the public offline cache.

## Data and access boundaries

- Supabase is the source of truth for saved text collections and memories.
- The evermore_collections and evermore_memories tables remain protected by owner-scoped RLS. The signed-in account can read and change only its own rows.
- The Memory Vault is private to one account. Shared contributions must use the separate Shared Family Albums invitation and review workflow; a family relationship does not grant Vault access.
- The companion service worker continues to cache only the public preview shell and stylesheet. It must not cache authenticated pages, API responses, private records, credentials, or user-generated content.
- The manual refresh control does not create offline drafts, background sync, or automatic conflict resolution. Refresh before editing on a second device; avoid editing the same record concurrently on multiple devices.
- JSON backup remains an explicit user-initiated download to the current device. It is not a cloud backup, restore workflow, or encrypted archive.

## Not enabled by this step

- Photo, audio, or video uploads; Storage object access; signed URLs; malware scanning; AI processing; voice or likeness generation.
- Offline access to private records or private-record caching.
- Automatic real-time push updates or conflict merging.
- Trusted-contact, beneficiary, or legacy transfer.
- A verified full-account deletion and recovery workflow.

## Verification and remaining release gates

The CI contract checks that the sync control is connected to the authenticated cloud loader, reports success/error/offline states, and does not add browser persistence or private-data caching. The SQL migration remains owner-scoped and unchanged by this step.

This is an implementation milestone, not a production security certification. Hosted Auth hardening, the Free-plan leaked-password protection limitation, MFA coverage, cross-account testing, account recovery/deletion, and independent security review remain open. Do not upgrade or incur charges without the owner's explicit approval.
