-- EVERMORE text-only Memory Vault schema for the active Infinity Accounts project.
-- All rows belong to one authenticated account. No media files are stored here.

create table public.evermore_collections (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references auth.users(id) on delete cascade,
  title text not null check (char_length(title) between 1 and 120),
  description text not null default '' check (char_length(description) <= 2000),
  occasion text not null default 'everyday'
    check (occasion in ('everyday','birthday','anniversary','holiday','milestone','tribute','farewell','other')),
  memory_date date,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table public.evermore_memories (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references auth.users(id) on delete cascade,
  collection_id uuid references public.evermore_collections(id) on delete cascade,
  title text not null check (char_length(title) between 1 and 120),
  story text not null default '' check (char_length(story) <= 10000),
  memory_date date,
  memory_type text not null default 'story'
    check (memory_type in ('story','letter','tribute','favorite_saying','milestone','other')),
  created_at timestamptz not null default now()
);

create index evermore_collections_owner_updated_idx
  on public.evermore_collections (owner_id, updated_at desc);
create index evermore_memories_owner_created_idx
  on public.evermore_memories (owner_id, created_at desc);
create index evermore_memories_collection_idx
  on public.evermore_memories (collection_id);

alter table public.evermore_collections enable row level security;
alter table public.evermore_memories enable row level security;

revoke all on public.evermore_collections from anon;
revoke all on public.evermore_memories from anon;
grant select, insert, update, delete on public.evermore_collections to authenticated;
grant select, insert, update, delete on public.evermore_memories to authenticated;

create policy "Evermore owners can read their collections"
  on public.evermore_collections for select to authenticated
  using (owner_id = (select auth.uid()));
create policy "Evermore owners can create their collections"
  on public.evermore_collections for insert to authenticated
  with check (owner_id = (select auth.uid()));
create policy "Evermore owners can update their collections"
  on public.evermore_collections for update to authenticated
  using (owner_id = (select auth.uid()))
  with check (owner_id = (select auth.uid()));
create policy "Evermore owners can delete their collections"
  on public.evermore_collections for delete to authenticated
  using (owner_id = (select auth.uid()));

create policy "Evermore owners can read their memories"
  on public.evermore_memories for select to authenticated
  using (owner_id = (select auth.uid()));
create policy "Evermore owners can create their memories"
  on public.evermore_memories for insert to authenticated
  with check (
    owner_id = (select auth.uid())
    and (
      collection_id is null
      or exists (
        select 1 from public.evermore_collections c
        where c.id = collection_id and c.owner_id = (select auth.uid())
      )
    )
  );
create policy "Evermore owners can update their memories"
  on public.evermore_memories for update to authenticated
  using (owner_id = (select auth.uid()))
  with check (
    owner_id = (select auth.uid())
    and (
      collection_id is null
      or exists (
        select 1 from public.evermore_collections c
        where c.id = collection_id and c.owner_id = (select auth.uid())
      )
    )
  );
create policy "Evermore owners can delete their memories"
  on public.evermore_memories for delete to authenticated
  using (owner_id = (select auth.uid()));

comment on table public.evermore_collections is
  'Private text-only EVERMORE collections; owner access is enforced by RLS.';
comment on table public.evermore_memories is
  'Private text-only EVERMORE memories; media uploads are not supported by this table.';
