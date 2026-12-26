-- EVERMORE persistent, owner-private evidence ledger. Text metadata only; no media uploads.
create table if not exists public.evermore_evidence_sources (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references auth.users(id) on delete cascade,
  person_label text not null default '' check (char_length(person_label) <= 120),
  source_title text not null check (char_length(btrim(source_title)) between 1 and 160),
  source_type text not null check (source_type in ('Photograph description','Home video description','Voice recording description','Letter or diary','Official record','Family interview','Family account','Other')),
  evidence_status text not null default 'uncertain' check (evidence_status in ('documented','corroborated','family-account','uncertain','creative')),
  source_date date,
  origin_note text not null default '' check (char_length(origin_note) <= 1200),
  evidence_notes text not null default '' check (char_length(evidence_notes) <= 4000),
  rights_status text not null default 'unknown-needs-review' check (rights_status in ('personal-family-copy','permission-confirmed','public-record','unknown-needs-review')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists evermore_evidence_sources_owner_created_idx on public.evermore_evidence_sources(owner_id, created_at desc);
alter table public.evermore_evidence_sources enable row level security;
revoke all on public.evermore_evidence_sources from anon, public;
grant select, insert, update, delete on public.evermore_evidence_sources to authenticated;
drop policy if exists "Owners read their private evidence sources" on public.evermore_evidence_sources;
drop policy if exists "Owners add their private evidence sources" on public.evermore_evidence_sources;
drop policy if exists "Owners update their private evidence sources" on public.evermore_evidence_sources;
drop policy if exists "Owners delete their private evidence sources" on public.evermore_evidence_sources;
create policy "Owners read their private evidence sources" on public.evermore_evidence_sources for select to authenticated using ((select auth.uid()) = owner_id);
create policy "Owners add their private evidence sources" on public.evermore_evidence_sources for insert to authenticated with check ((select auth.uid()) = owner_id);
create policy "Owners update their private evidence sources" on public.evermore_evidence_sources for update to authenticated using ((select auth.uid()) = owner_id) with check ((select auth.uid()) = owner_id);
create policy "Owners delete their private evidence sources" on public.evermore_evidence_sources for delete to authenticated using ((select auth.uid()) = owner_id);
comment on table public.evermore_evidence_sources is 'Owner-private text-only provenance ledger for family history. Not a legal rights verification system; no media files are stored.';
