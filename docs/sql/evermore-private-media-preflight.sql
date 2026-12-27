-- EVERMORE Step 2: read-only private-media preflight.
-- Run in the Supabase SQL editor for project pbapbzmkzfvjqcpdjhnq.
-- This script makes no changes. It verifies the intended fail-closed baseline.

with checks as (
  select
    'private_bucket_exists'::text as check_name,
    exists (
      select 1 from storage.buckets
      where id = 'evermore-private' and public = false
    ) as passed,
    'evermore-private exists and is not public'::text as expected
  union all
  select
    'bucket_is_empty',
    exists (
      select 1 from storage.buckets b
      where b.id = 'evermore-private'
        and not exists (select 1 from storage.objects o where o.bucket_id = b.id)
    ),
    'no media objects are stored yet'
  union all
  select
    'bucket_size_limit',
    exists (
      select 1 from storage.buckets
      where id = 'evermore-private' and file_size_limit = 20971520
    ),
    'maximum object size is 20 MiB'
  union all
  select
    'storage_has_no_client_policies',
    not exists (select 1 from pg_policies where schemaname = 'storage' and tablename = 'objects'),
    'no Storage object policies have been opened'
  union all
  select
    'private_media_tables_have_rls',
    (
      select count(*) = 2 and bool_and(c.relrowsecurity)
      from pg_class c
      join pg_namespace n on n.oid = c.relnamespace
      where n.nspname = 'private'
        and c.relname in ('evermore_media_assets', 'evermore_media_asset_events')
        and c.relkind = 'r'
    ),
    'both private registry tables exist and have RLS enabled'
  union all
  select
    'no_client_table_privileges',
    not (
      has_table_privilege('anon', 'private.evermore_media_assets', 'SELECT')
      or has_table_privilege('anon', 'private.evermore_media_assets', 'INSERT')
      or has_table_privilege('anon', 'private.evermore_media_assets', 'UPDATE')
      or has_table_privilege('anon', 'private.evermore_media_assets', 'DELETE')
      or has_table_privilege('authenticated', 'private.evermore_media_assets', 'SELECT')
      or has_table_privilege('authenticated', 'private.evermore_media_assets', 'INSERT')
      or has_table_privilege('authenticated', 'private.evermore_media_assets', 'UPDATE')
      or has_table_privilege('authenticated', 'private.evermore_media_assets', 'DELETE')
      or has_table_privilege('anon', 'private.evermore_media_asset_events', 'SELECT')
      or has_table_privilege('anon', 'private.evermore_media_asset_events', 'INSERT')
      or has_table_privilege('anon', 'private.evermore_media_asset_events', 'UPDATE')
      or has_table_privilege('anon', 'private.evermore_media_asset_events', 'DELETE')
      or has_table_privilege('authenticated', 'private.evermore_media_asset_events', 'SELECT')
      or has_table_privilege('authenticated', 'private.evermore_media_asset_events', 'INSERT')
      or has_table_privilege('authenticated', 'private.evermore_media_asset_events', 'UPDATE')
      or has_table_privilege('authenticated', 'private.evermore_media_asset_events', 'DELETE')
    ),
    'anon and authenticated have no direct privileges on private media tables'
)
select check_name, passed, expected
from checks
order by check_name;
