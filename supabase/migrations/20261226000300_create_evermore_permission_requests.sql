-- EVERMORE permission-request metadata only. This is not proof of legal authority or consent.
create table if not exists public.evermore_permission_requests (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references auth.users(id) on delete cascade,
  collection_id uuid null references public.evermore_collections(id) on delete set null,
  permission_type text not null check (permission_type in (
    'photo_likeness', 'voice', 'video', 'ai_derivative', 'public_sharing'
  )),
  subject_status text not null check (subject_status in (
    'living', 'deceased', 'unknown', 'not_applicable'
  )),
  grantor_role text not null check (grantor_role in (
    'self', 'subject', 'estate_representative', 'authorized_representative', 'other'
  )),
  policy_version text not null check (char_length(policy_version) between 1 and 40),
  status text not null default 'submitted' check (status in ('submitted', 'withdrawn')),
  created_at timestamptz not null default now(),
  submitted_at timestamptz not null default now(),
  withdrawn_at timestamptz null,
  constraint evermore_permission_withdrawal_consistent check (
    (status = 'submitted' and withdrawn_at is null)
    or (status = 'withdrawn' and withdrawn_at is not null)
  ),
  constraint evermore_permission_collection_owner check (
    collection_id is null or exists (
      select 1 from public.evermore_collections c
      where c.id = collection_id and c.owner_id = owner_id
    )
  )
);

comment on table public.evermore_permission_requests is
  'Owner-scoped metadata for a permission request or withdrawal. Not proof of consent, identity, legal authority, or review approval. No media or evidence is stored.';

alter table public.evermore_permission_requests enable row level security;

revoke all on public.evermore_permission_requests from anon, authenticated;
grant select on public.evermore_permission_requests to authenticated;
grant insert (owner_id, collection_id, permission_type, subject_status, grantor_role, policy_version)
  on public.evermore_permission_requests to authenticated;
grant update (status, withdrawn_at)
  on public.evermore_permission_requests to authenticated;

create policy "Owners can view their own EVERMORE permission requests"
  on public.evermore_permission_requests
  for select to authenticated
  using (owner_id = (select auth.uid()));

create policy "Owners can submit their own EVERMORE permission requests"
  on public.evermore_permission_requests
  for insert to authenticated
  with check (
    owner_id = (select auth.uid())
    and status = 'submitted'
    and withdrawn_at is null
    and (
      collection_id is null
      or exists (
        select 1 from public.evermore_collections c
        where c.id = collection_id and c.owner_id = (select auth.uid())
      )
    )
  );

create policy "Owners can withdraw their own submitted EVERMORE requests"
  on public.evermore_permission_requests
  for update to authenticated
  using (
    owner_id = (select auth.uid())
    and status = 'submitted'
  )
  with check (
    owner_id = (select auth.uid())
    and status = 'withdrawn'
    and withdrawn_at is not null
  );
