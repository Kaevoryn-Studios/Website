-- EVERMORE Human Review Console: reviewer access is based only on server-managed app_metadata.
-- Never use user_metadata for authorization; users can edit it themselves.
create schema if not exists private;

create table if not exists public.evermore_permission_review_events (
  id uuid primary key default gen_random_uuid(),
  permission_request_id uuid not null references public.evermore_permission_requests(id) on delete restrict,
  reviewer_id uuid not null references auth.users(id) on delete restrict,
  decision text not null check (decision in ('needs_information','approved_limited','declined')),
  review_note text null check (review_note is null or char_length(review_note) <= 1000),
  created_at timestamptz not null default now()
);

alter table public.evermore_permission_review_events enable row level security;
revoke all on public.evermore_permission_review_events from anon, authenticated;
grant select on public.evermore_permission_review_events to authenticated;

create policy "Authorized EVERMORE reviewers can view review events"
on public.evermore_permission_review_events
for select to authenticated
using (coalesce((select auth.jwt()->'app_metadata'->>'evermore_reviewer'),'false') = 'true');

create policy "Authorized EVERMORE reviewers can view all requests"
on public.evermore_permission_requests
for select to authenticated
using (coalesce((select auth.jwt()->'app_metadata'->>'evermore_reviewer'),'false') = 'true');

create index if not exists evermore_permission_review_events_request_idx
on public.evermore_permission_review_events(permission_request_id, created_at desc);

create or replace function private.record_evermore_permission_review(
  p_request_id uuid,
  p_decision text,
  p_note text default null
)
returns boolean
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_reviewer uuid := auth.uid();
  v_updated uuid;
begin
  if v_reviewer is null
     or coalesce((auth.jwt()->'app_metadata'->>'evermore_reviewer'),'false') <> 'true' then
    raise exception 'Reviewer access required' using errcode = '42501';
  end if;
  if p_decision not in ('needs_information','approved_limited','declined') then
    raise exception 'Unsupported review decision' using errcode = '22023';
  end if;
  if p_note is not null and char_length(p_note) > 1000 then
    raise exception 'Review note is too long' using errcode = '22023';
  end if;
  update public.evermore_permission_requests
     set review_status = p_decision, reviewed_at = now()
   where id = p_request_id and status = 'submitted'
     and review_status in ('not_reviewed','needs_information')
   returning id into v_updated;
  if v_updated is null then return false; end if;
  insert into public.evermore_permission_review_events
    (permission_request_id, reviewer_id, decision, review_note)
  values (v_updated, v_reviewer, p_decision, nullif(btrim(p_note), ''));
  return true;
end;
$$;

revoke all on function private.record_evermore_permission_review(uuid,text,text) from public, anon;
grant usage on schema private to authenticated;
grant execute on function private.record_evermore_permission_review(uuid,text,text) to authenticated;

comment on table public.evermore_permission_review_events is
  'Append-only audit trail for authorized human review decisions. Not proof of legal authority or consent.';
comment on function private.record_evermore_permission_review(uuid,text,text) is
  'Atomic reviewer-only decision and audit insert. Requires server-managed app_metadata.evermore_reviewer=true. A limited approval is not automatic authorization for media processing.';
