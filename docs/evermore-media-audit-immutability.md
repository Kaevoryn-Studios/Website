# EVERMORE media audit immutability

## Change

The media lifecycle event registry, `private.evermore_media_asset_events`, now has database triggers that reject:

- Row updates
- Row deletes
- Table truncation

The trigger function is `SECURITY INVOKER`, has an empty `search_path`, performs no data reads or writes, and raises SQLSTATE `55000`. Execute is revoked from `PUBLIC`, `anon`, `authenticated`, and `service_role`; the function is only reached through its attached triggers.

## Why

A security event history should not be silently edited or erased through normal SQL paths. This is defense in depth, not tamper-proof storage: database owners and superusers can disable triggers or alter schema objects. A future high-assurance audit design may also need external append-only/WORM retention.

## Verification

After applying the migration, run:

```sql
select tgname, tgenabled
from pg_trigger
where tgrelid = 'private.evermore_media_asset_events'::regclass
  and not tgisinternal
order by tgname;

select p.proname, p.prosecdef, p.proconfig
from pg_proc p
join pg_namespace n on n.oid = p.pronamespace
where n.nspname = 'private'
  and p.proname = 'evermore_reject_media_audit_mutation';

select
  has_table_privilege('anon', 'private.evermore_media_asset_events', 'select') as anon_select,
  has_table_privilege('authenticated', 'private.evermore_media_asset_events', 'select') as authenticated_select,
  has_table_privilege('anon', 'private.evermore_media_asset_events', 'insert') as anon_insert,
  has_table_privilege('authenticated', 'private.evermore_media_asset_events', 'insert') as authenticated_insert;
```

Expected: both triggers enabled; function is not SECURITY DEFINER and pins an empty search path; all four client privilege checks are false.

## Safety boundary

This change does not create an upload endpoint, Storage policy, reservation, scanner, signed URL, or media processing permission. The `evermore-private` bucket remains private and empty; uploads remain disabled.
