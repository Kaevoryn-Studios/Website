-- Keep the EVERMORE media lifecycle audit append-only.
-- This is defense in depth: database owners/superusers can still disable triggers,
-- but ordinary UPDATE, DELETE, and TRUNCATE paths are rejected.
create or replace function private.evermore_reject_media_audit_mutation()
returns trigger
language plpgsql
security invoker
set search_path = ''
as $$
begin
  raise exception using
    errcode = '55000',
    message = 'EVERMORE media audit events are append-only';
end;
$$;

revoke all on function private.evermore_reject_media_audit_mutation() from public, anon, authenticated, service_role;

drop trigger if exists evermore_media_events_reject_update_delete
  on private.evermore_media_asset_events;
create trigger evermore_media_events_reject_update_delete
before update or delete on private.evermore_media_asset_events
for each row
execute function private.evermore_reject_media_audit_mutation();

drop trigger if exists evermore_media_events_reject_truncate
  on private.evermore_media_asset_events;
create trigger evermore_media_events_reject_truncate
before truncate on private.evermore_media_asset_events
for each statement
execute function private.evermore_reject_media_audit_mutation();

comment on function private.evermore_reject_media_audit_mutation() is
  'Rejects UPDATE, DELETE, and TRUNCATE on the EVERMORE media audit log. Append-only defense in depth; privileged owners can still disable triggers.';
