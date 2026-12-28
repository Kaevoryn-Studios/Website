# Public table least-privilege hardening

## Applied migrations
- `20261228025512_restrict_public_table_ddl_privileges`
- `20261228025804_restrict_public_function_default_execute`

These versions match the live Supabase migration history.

## Change
The live Infinity Accounts database review found that browser roles had unnecessary
`TRUNCATE`, `TRIGGER`, and `REFERENCES` privileges on several public tables.
These are not needed by the website's normal data operations. In particular,
`TRUNCATE` is not governed by row-level security in the same way as row-level
DML.

The migration revokes those three privileges from `anon` and `authenticated`
on every existing public ordinary/partitioned table. It preserves existing
`SELECT`, `INSERT`, `UPDATE`, and `DELETE` grants, so RLS policies continue
to control row access.

It also changes default privileges for future public tables created by
`postgres`, the role used for normal project migrations, so the same three
privileges are not automatically granted to browser roles. New public
functions created by `postgres` also no longer automatically grant execution
to `PUBLIC`, `anon`, or `authenticated`; each callable RPC must receive an
intentional explicit grant. Existing function permissions are unchanged.

The live function audit confirmed that current public functions already deny
`anon` execution and only the intended RPC wrappers allow `authenticated`
execution. The new default affects future functions only.

## Verification
After applying the migration to the live Infinity Accounts project:
- All existing public tables report the three privileges false for both
  `anon` and `authenticated`.
- Existing authenticated CRUD grants remain unchanged.
- No records were inserted, updated, or deleted.
- No RLS policies were changed.

Supabase's separate `supabase_admin` default ACL could not be modified by the
available migration role (permission denied). This does not affect the verified
current tables or postgres-owned future migrations; tables created directly
under `supabase_admin` would require a privileged owner-level default-ACL
change. Do not claim that case is covered.

## Safety
No user accounts, production fixtures, media objects, or storage policies were
created. Private media upload remains disabled pending the full quarantine,
validation, malware-review, consent, release, withdrawal, and deletion pipeline.
