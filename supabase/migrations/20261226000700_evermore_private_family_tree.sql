-- EVERMORE private Family Tree. Each record belongs to one signed-in account only.
create table if not exists public.evermore_family_tree_people (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references auth.users(id) on delete cascade,
  person_name text not null check (char_length(btrim(person_name)) between 1 and 120),
  relationship text not null check (char_length(btrim(relationship)) between 1 and 80),
  generation text not null check (generation in ('Earlier generations','Grandparents','Parents and guardians','My generation','Children','Future generations')),
  generation_order smallint generated always as (
    case generation
      when 'Earlier generations' then 1
      when 'Grandparents' then 2
      when 'Parents and guardians' then 3
      when 'My generation' then 4
      when 'Children' then 5
      else 6
    end
  ) stored,
  family_branch text not null default '' check (char_length(family_branch) <= 80),
  birth_date date,
  remembering_date date,
  story text not null default '' check (char_length(story) <= 3000),
  created_at timestamptz not null default now()
);
create index if not exists evermore_family_tree_people_owner_generation_idx
  on public.evermore_family_tree_people(owner_id,generation_order,person_name);
alter table public.evermore_family_tree_people enable row level security;
drop policy if exists "Owners manage their private family tree" on public.evermore_family_tree_people;
create policy "Owners manage their private family tree"
  on public.evermore_family_tree_people for all to authenticated
  using (owner_id=(select auth.uid()))
  with check (owner_id=(select auth.uid()));
revoke all on public.evermore_family_tree_people from anon,public;
grant select,insert,update,delete on public.evermore_family_tree_people to authenticated;
comment on table public.evermore_family_tree_people is
  'Private text-only family directory; each signed-in account can access only its own entries. Not a legal genealogy or identity verification service.';
