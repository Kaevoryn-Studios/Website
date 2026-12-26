create table if not exists private.evermore_media_assets (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references auth.users(id) on delete restrict,
  permission_request_id uuid not null references public.evermore_permission_requests(id) on delete restrict,
  bucket_id text not null default 'evermore-private' check (bucket_id = 'evermore-private'),
  object_path text not null unique,
  declared_mime text not null check (declared_mime in ('image/jpeg','image/png','image/webp','audio/mpeg','audio/wav','audio/mp4','audio/x-m4a','video/mp4','video/quicktime')),
  detected_mime text,
  byte_size bigint not null check (byte_size > 0 and byte_size <= 20971520),
  sha256_hex text check (sha256_hex is null or sha256_hex ~ '^[0-9a-f]{64}$'),
  lifecycle_status text not null default 'intake_disabled' check (lifecycle_status in ('intake_disabled','awaiting_upload','quarantined','scanning','rejected','approved_for_private_archive','deletion_pending','deleted')),
  malware_scan_status text not null default 'not_started' check (malware_scan_status in ('not_started','pending','running','clean','infected','error')),
  retention_until timestamptz,
  uploaded_at timestamptz,
  scanned_at timestamptz,
  deleted_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint evermore_media_assets_owner_path check (split_part(object_path, '/', 1) = owner_id::text)
);
create index if not exists evermore_media_assets_owner_created_idx on private.evermore_media_assets (owner_id, created_at desc);
create index if not exists evermore_media_assets_status_idx on private.evermore_media_assets (lifecycle_status, malware_scan_status);
create table if not exists private.evermore_media_asset_events (
  id uuid primary key default gen_random_uuid(),
  asset_id uuid not null references private.evermore_media_assets(id) on delete restrict,
  actor_id uuid references auth.users(id) on delete set null,
  event_type text not null check (event_type in ('intake_reserved','upload_completed','scan_started','scan_clean','scan_infected','scan_error','human_review_approved','human_review_rejected','retention_scheduled','deletion_requested','object_deleted','access_revoked')),
  event_note text not null default '' check (char_length(event_note) <= 500),
  created_at timestamptz not null default now()
);
create index if not exists evermore_media_asset_events_asset_created_idx on private.evermore_media_asset_events (asset_id, created_at desc);
alter table private.evermore_media_assets enable row level security;
alter table private.evermore_media_asset_events enable row level security;
revoke all on table private.evermore_media_assets from public, anon, authenticated;
revoke all on table private.evermore_media_asset_events from public, anon, authenticated;
comment on table private.evermore_media_assets is 'Server-only media registry. Intake remains disabled; no client or Storage object policies are granted by this migration.';
comment on table private.evermore_media_asset_events is 'Append-only server-side audit events for future media lifecycle operations. No client access is granted.';
comment on column private.evermore_media_assets.permission_request_id is 'Links to a permission request; that request is not by itself proof of legal authority or consent.';
comment on column private.evermore_media_assets.lifecycle_status is 'No transition or upload endpoint is enabled by this schema. Human review and security controls are required before private archive approval.';