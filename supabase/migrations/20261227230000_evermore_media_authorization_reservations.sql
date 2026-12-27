-- EVERMORE: asset-specific authorization and one-time reservation foundation.
-- Additive only. No Storage policies, bucket URLs, or upload endpoint are created.

create table if not exists private.evermore_media_authorizations (
  asset_id uuid primary key references private.evermore_media_assets(id) on delete restrict,
  family_id uuid not null references public.families(id) on delete restrict,
  owner_id uuid not null references auth.users(id) on delete restrict,
  authorized_user_id uuid not null references auth.users(id) on delete restrict,
  permission_request_id uuid not null references public.evermore_permission_requests(id) on delete restrict,
  scope text not null check (char_length(scope) between 1 and 80),
  authorization_status text not null default 'pending'
    check (authorization_status in ('pending','authorized','revoked')),
  authorization_basis text
    check (authorization_basis is null or authorization_basis in
      ('subject_consent_verified','legal_authority_verified','self_owned_content','other_documented')),
  evidence_reference text check (evidence_reference is null or char_length(evidence_reference) <= 500),
  authorized_by uuid references auth.users(id) on delete restrict,
  authorized_at timestamptz,
  revoked_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint evermore_media_authorization_approval_complete check (
    authorization_status <> 'authorized'
    or (authorization_basis is not null and evidence_reference is not null
        and authorized_by is not null and authorized_by <> authorized_user_id
        and authorized_at is not null and revoked_at is null)
  ),
  constraint evermore_media_authorization_revocation_complete check (
    authorization_status <> 'revoked' or revoked_at is not null
  )
);

create index if not exists evermore_media_authorizations_family_user_idx
  on private.evermore_media_authorizations (family_id, authorized_user_id, authorization_status);

create table if not exists private.evermore_media_upload_reservations (
  id uuid primary key default gen_random_uuid(),
  asset_id uuid not null references private.evermore_media_assets(id) on delete restrict,
  actor_id uuid not null references auth.users(id) on delete restrict,
  token_hash text not null unique check (token_hash ~ '^[0-9a-f]{64}$'),
  status text not null default 'issued'
    check (status in ('issued','consumed','expired','revoked')),
  expires_at timestamptz not null,
  consumed_at timestamptz,
  created_at timestamptz not null default now(),
  constraint evermore_media_reservation_expiry check (expires_at > created_at),
  constraint evermore_media_reservation_consumed check (
    (status = 'consumed' and consumed_at is not null)
    or (status <> 'consumed' and consumed_at is null)
  )
);

create unique index if not exists evermore_media_one_active_reservation_per_asset
  on private.evermore_media_upload_reservations (asset_id)
  where status = 'issued';

create index if not exists evermore_media_reservations_actor_expiry_idx
  on private.evermore_media_upload_reservations (actor_id, expires_at desc);

alter table private.evermore_media_authorizations enable row level security;
alter table private.evermore_media_upload_reservations enable row level security;
revoke all on table private.evermore_media_authorizations from public, anon, authenticated;
revoke all on table private.evermore_media_upload_reservations from public, anon, authenticated;
grant usage on schema private to service_role;

comment on table private.evermore_media_authorizations is
  'Server-managed, per-asset and per-family authorization. Membership, invitations, and permission-review decisions do not create these records.';
comment on table private.evermore_media_upload_reservations is
  'Server-only, short-lived, single-active reservation records. Reservation tokens are stored only as SHA-256 hashes; this is not an upload URL.';

create or replace function private.evermore_create_media_upload_reservation(
  p_actor_id uuid,
  p_asset_id uuid,
  p_token_hash text
)
returns table(reservation_id uuid, expires_at timestamptz)
language plpgsql
security definer
set search_path = ''
as $function$
declare
  v_asset record;
  v_reservation_id uuid;
  v_expires_at timestamptz;
  v_expired_count integer := 0;
begin
  if p_actor_id is null or p_asset_id is null
     or p_token_hash is null or p_token_hash !~ '^[0-9a-f]{64}$' then
    raise exception 'Reservation request is invalid' using errcode = '22023';
  end if;

  select a.id, a.owner_id, a.permission_request_id, a.object_path,
         a.declared_mime, a.byte_size, a.lifecycle_status,
         z.family_id, z.authorized_user_id, z.scope, z.authorization_status,
         z.revoked_at, z.owner_id as authorization_owner_id,
         z.permission_request_id as authorization_permission_id,
         p.owner_id as request_owner_id, p.permission_type,
         p.status as request_status, p.withdrawn_at
    into v_asset
    from private.evermore_media_assets a
    join private.evermore_media_authorizations z on z.asset_id = a.id
    join public.evermore_permission_requests p on p.id = a.permission_request_id
   where a.id = p_asset_id
     and z.authorized_user_id = p_actor_id
     and z.authorization_status = 'authorized'
     and z.revoked_at is null
     and z.owner_id = a.owner_id
     and z.permission_request_id = a.permission_request_id
     and z.scope = p.permission_type
     and p.owner_id = a.owner_id
     and p.withdrawn_at is null
     and p.status <> 'withdrawn'
     and private.is_infinity_family_member(z.family_id, p_actor_id)
   for update of a;

  if not found then
    raise exception 'Asset is not eligible for reservation' using errcode = '42501';
  end if;

  update private.evermore_media_upload_reservations r
     set status = 'expired'
   where r.asset_id = p_asset_id
     and r.status = 'issued'
     and r.expires_at <= pg_catalog.clock_timestamp();
  get diagnostics v_expired_count = row_count;

  if exists (
    select 1 from private.evermore_media_upload_reservations r
     where r.asset_id = p_asset_id and r.status = 'issued'
  ) then
    raise exception 'An active reservation already exists' using errcode = '55000';
  end if;

  if v_asset.lifecycle_status = 'awaiting_upload' and v_expired_count > 0 then
    update private.evermore_media_assets
       set lifecycle_status = 'intake_disabled', updated_at = pg_catalog.clock_timestamp()
     where id = p_asset_id;
    v_asset.lifecycle_status := 'intake_disabled';
  end if;

  if v_asset.lifecycle_status <> 'intake_disabled' then
    raise exception 'Asset is not eligible for reservation' using errcode = '42501';
  end if;

  v_expires_at := pg_catalog.clock_timestamp() + interval '10 minutes';

  insert into private.evermore_media_upload_reservations
    (asset_id, actor_id, token_hash, status, expires_at)
  values
    (p_asset_id, p_actor_id, p_token_hash, 'issued', v_expires_at)
  returning id into v_reservation_id;

  update private.evermore_media_assets
     set lifecycle_status = 'awaiting_upload',
         updated_at = pg_catalog.clock_timestamp()
   where id = p_asset_id;

  insert into private.evermore_media_asset_events (asset_id, actor_id, event_type, event_note)
  values (p_asset_id, p_actor_id, 'intake_reserved', 'Ten-minute reservation issued; no upload URL created.');

  return query select v_reservation_id, v_expires_at;
end;
$function$;

revoke all on function private.evermore_create_media_upload_reservation(uuid,uuid,text)
  from public, anon, authenticated;
grant execute on function private.evermore_create_media_upload_reservation(uuid,uuid,text)
  to service_role;

create or replace function public.evermore_create_media_upload_reservation(
  p_actor_id uuid,
  p_asset_id uuid,
  p_token_hash text
)
returns table(reservation_id uuid, expires_at timestamptz)
language sql
security invoker
set search_path = ''
as $function$
  select * from private.evermore_create_media_upload_reservation(p_actor_id, p_asset_id, p_token_hash);
$function$;

revoke all on function public.evermore_create_media_upload_reservation(uuid,uuid,text)
  from public, anon, authenticated;
grant execute on function public.evermore_create_media_upload_reservation(uuid,uuid,text)
  to service_role;

comment on function public.evermore_create_media_upload_reservation(uuid,uuid,text) is
  'Service-role-only reservation RPC. Rechecks live family membership, explicit per-asset authorization, and non-withdrawn owner permission. Creates no Storage upload URL.';
