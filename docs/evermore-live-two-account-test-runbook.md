# EVERMORE Step 5 — Live two-account privacy test runbook

**Status:** Prepared; execution is blocked until an isolated test environment and two test identities are available.

This runbook is intentionally operational only. It does not create users, insert rows, change policies, call privileged RPCs, or enable media. Do not use real family records, photos, videos, invitation tokens, passwords, or production customer accounts.

## Safety gate — do not start until all are true

- [ ] A non-production Supabase environment is available and confirmed not to contain real family data.
- [ ] The website build under test points only to that non-production environment.
- [ ] Two separate test identities (Account A and Account B) can sign in independently.
- [ ] Both identities use test-only email addresses controlled by the project owner.
- [ ] A cleanup method is known for test users and every synthetic record.
- [ ] Media upload, object storage write, and media retrieval remain disabled.

**Do not create test identities or synthetic records in the live production project just to complete this checklist.** A Supabase development branch can incur charges; do not create one unless its cost is explicitly reviewed and approved. If no isolated environment is available at $0, leave the live test blocked rather than risking production data or an unexpected bill.

## Test fixture design

Use only synthetic text such as the labels below. Never use real names, dates of birth, family relationships, photographs, or personal stories.

| Fixture | Account A | Account B |
|---|---|---|
| Private collection | `TEST-A-PRIVATE` | `TEST-B-PRIVATE` |
| Memory | `A-SECRET-CANARY-731` | `B-SECRET-CANARY-842` |
| Family Tree person | `A-TREE-CANARY` | `B-TREE-CANARY` |
| Shared album | `A-ALBUM-TEST` | `B-ALBUM-TEST` |

Keep the canary strings private to the test operator. Do not paste access tokens, session cookies, passwords, or invitation bearer tokens into test reports or chat.

## Execution sequence

### 1. Establish separate sessions

1. Open Account A in one isolated browser profile.
2. Open Account B in a different isolated browser profile (not merely another tab sharing the same session).
3. Confirm each profile shows the expected test identity.
4. Record the test environment URL, build/commit, and date. Do not record credentials or tokens.

### 2. Private Memory Vault and Family Tree

1. As A, create the A-only collection, memory, and Family Tree canary.
2. Confirm A can read and update its own canaries.
3. As B, confirm B sees only B's own records.
4. Using the normal application UI, attempt to open A's known synthetic record identifiers while signed in as B.
5. Where the application exposes supported edit/delete actions, attempt the cross-account operation and verify it is denied without changing A's data.
6. Return to A and confirm the canaries remain unchanged.

**Pass condition:** B cannot read, modify, delete, or reassign A's private records. A remains able to access its own records.

### 3. Shared album roles and pending entries

1. As A, create a test album and invite B using B's test email.
2. Accept the invitation while signed in as B.
3. Verify the assigned role in the application.
4. As B, test only the actions permitted to that role.
5. If contributor access is available, submit a synthetic pending entry and verify it is attributed to B.
6. Verify B cannot approve its own pending entry, impersonate another author, or manage album ownership.
7. Verify an unrelated account cannot see the pending entry. Verify the author and album owner can see it where intended.
8. Remove B from the album and verify B loses access on the next server request.

**Pass condition:** owner/viewer/contributor permissions match the documented role boundaries; removal takes effect on the next request.

### 4. Invitation boundary checks

Using only test identities and the normal invitation flow, verify that invitations cannot be accepted by the wrong email identity, and that expired, revoked, or already-used invitations are rejected. Never expose or store the invitation token in the report.

**Pass condition:** only the intended test identity can accept a valid invitation, and invalid/replayed invitations fail closed.

### 5. Media authorization boundary — reservation only

Do not upload, download, or retrieve any media bytes. Do not create Storage objects or request signed URLs.

If a supported test-only reservation interface exists, verify that missing, mismatched, revoked, or withdrawn asset authorization is rejected, and that any accepted response contains no upload URL or retrieval URL. If no such safe test interface exists, mark this section **NOT RUN**; do not invent an endpoint or call internal functions directly.

**Pass condition:** unauthorized reservations fail closed; no media bytes or storage access are enabled.

## Result log

Record only the test environment name, commit/build identifier, test date, pass/fail/not-run status, and sanitized error category. Do not include emails, tokens, cookies, record contents, or personal information.

| Area | Result | Notes (sanitized only) |
|---|---|---|
| Separate sessions | NOT RUN | |
| A reads/writes own private records | NOT RUN | |
| B blocked from A's private records | NOT RUN | |
| Album owner/viewer/contributor boundaries | NOT RUN | |
| Pending-entry visibility and self-approval block | NOT RUN | |
| Invitation identity/expiry/revocation/replay | NOT RUN | |
| Membership removal takes effect | NOT RUN | |
| Media reservation authorization | NOT RUN | |
| No upload/retrieval URL or media bytes | NOT RUN | |
| Test fixture cleanup verified | NOT RUN | |

## Cleanup and release gate

1. Delete all synthetic test records using the supported application/admin cleanup path for the isolated test environment.
2. Delete test identities only after confirming no test fixtures remain attached.
3. Verify the test environment contains no canary strings or test album entries.
4. Preserve only the sanitized result log.
5. Keep production media intake and retrieval disabled until live two-account testing passes and the separate quarantine, malware scanning, human review, permission revalidation, withdrawal/deletion, audit, and vendor controls are implemented and reviewed.

## Current known limitation

The production preflight found zero records in the primary EVERMORE text and shared-album tables. That is useful evidence that there were no existing fixtures to inspect, but it does not prove cross-account isolation. Static CI checks and database policy inspection are not substitutes for this live test.