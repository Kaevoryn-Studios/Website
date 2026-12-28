# EVERMORE isolated shared-album authorization test

This test extends the disposable PostgreSQL 17 integration workflow. It applies the repository's existing shared-album, owner-review/member-management, and public SECURITY INVOKER wrapper migrations to a temporary CI database. It does not connect to Supabase, use credentials, create real users, or touch production data.

## Synthetic account coverage

- Owner creates a text-only album and an email-bound invitation.
- Invited account accepts once; reuse is rejected.
- A viewer can read the album and membership but cannot create entries.
- The owner can list invitations and members and promote a viewer to contributor.
- A contributor can submit a pending entry but cannot self-approve it.
- Only the owner can review and approve a submission.
- An unrelated account cannot read the album or entries, create invitations, list owner-only data, review entries, or change member roles.
- Wrong-email, revoked, and expired invitations are rejected.
- Removing a member removes their album and entry visibility.
- Browser roles have no direct SELECT/INSERT/UPDATE/DELETE privileges on the invitation table.

The test uses synthetic .invalid email addresses and temporary records only. It does not test hosted Supabase Auth/PostgREST behavior, browser sessions, email delivery, or every concurrency/race condition. The separate hosted two-account runbook remains required before declaring the live application fully validated.

## Safety boundary

No production Supabase configuration or records are changed. Media uploads, signed URLs, object retrieval, and private media release remain disabled.
