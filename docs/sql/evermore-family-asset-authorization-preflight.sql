-- EVERMORE family + asset authorization preflight
-- Read-only inspection. Run against the connected Supabase project.
-- This does not create policies, grant access, or enable media operations.

-- 1. RLS state for family and private-media tables.
select n.nspname as schema_name,
       c.relname as table_name,
       c.relrowsecurity as rls_enabled,
       c.relforcerowsecurity as rls_forced
from pg_class c
join pg_namespace n on n.oid = c.relnamespace
where (n.nspname = 'public' and c.relname in ('families','family_members','family_invitations'))
   or (n.nspname = 'private' and c.relname in ('evermore_media_assets','evermore_media_asset_events'))
order by n.nspname, c.relname;

-- 2. Direct privileges for API roles on the private media registry.
select table_name,
       has_table_privilege('anon', format('private.%I', table_name), 'SELECT') as anon_select,
       has_table_privilege('anon', format('private.%I', table_name), 'INSERT') as anon_insert,
       has_table_privilege('authenticated', format('private.%I', table_name), 'SELECT') as authenticated_select,
       has_table_privilege('authenticated', format('private.%I', table_name), 'INSERT') as authenticated_insert,
       has_table_privilege('authenticated', format('private.%I', table_name), 'UPDATE') as authenticated_update,
       has_table_privilege('authenticated', format('private.%I', table_name), 'DELETE') as authenticated_delete
from (values ('evermore_media_assets'), ('evermore_media_asset_events')) as t(table_name)
order by table_name;

-- 3. Family membership policies. Review the INSERT policy carefully:
-- owner-managed membership is not evidence of media consent or legal authority.
select schemaname, tablename, policyname, roles, cmd, qual, with_check
from pg_policies
where schemaname = 'public'
  and tablename in ('families','family_members','family_invitations')
order by tablename, policyname;

-- 4. Confirm the current media registry has no family-specific authorization
-- relation yet. A future migration should add one with no client privileges.
select table_schema, table_name
from information_schema.tables
where table_schema = 'private'
  and table_name ilike '%media%authoriz%'
order by table_name;

-- 5. Confirm there are still no browser Storage object policies.
select count(*)::integer as storage_object_policy_count
from pg_policies
where schemaname = 'storage'
  and tablename = 'objects';

-- 6. Confirm the private media bucket remains private and empty.
select b.id, b.public, b.file_size_limit, count(o.id)::bigint as object_count
from storage.buckets b
left join storage.objects o on o.bucket_id = b.id
where b.id = 'evermore-private'
group by b.id, b.public, b.file_size_limit;
