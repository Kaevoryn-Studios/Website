# MY INFINITY guest-data privilege hardening

## Change applied

The connected `Infinity Accounts` Supabase project (`pbapbzmkzfvjqcpdjhnq`) received migration `restrict_guest_data_privileges` (`20261228025034`). It revokes `REFERENCES`, `TRIGGER`, and `TRUNCATE` from the `authenticated` role on `public.guest_data`.

## Why

The My Infinity browser companion uses authenticated row-scoped `SELECT`, `INSERT`, `UPDATE`, and `DELETE` operations for its private guest saves. It does not need to truncate the table, create triggers, or create foreign-key references. In particular, `TRUNCATE` is not governed by row-level security, so withholding it reduces the impact of an over-privileged authenticated session.

## Verification

A read-only privilege check immediately after the migration confirmed:

- `anon`: no SELECT, INSERT, UPDATE, DELETE, TRUNCATE, TRIGGER, or REFERENCES privileges.
- `authenticated`: SELECT, INSERT, UPDATE, and DELETE remain available; TRUNCATE, TRIGGER, and REFERENCES are denied.
- `service_role`: existing server-side privileges remain unchanged.
- RLS remains enabled on `public.guest_data` with the existing four owner-scoped policies for read, insert, update, and delete, all using `auth.uid()` against `user_id`.
- The table contained zero rows at the time of the audit.

No user records were created, modified, or deleted. No application data or RLS policies were changed.
