-- EVERMORE family review queue and owner-controlled shared-album membership.
-- New contributor entries remain private until the album owner approves them.
alter table public.evermore_shared_album_entries
  add column if not exists review_status text not null default 'approved'
    check (review_status in ('pending','approved','declined')),
  add column if not exists reviewed_by uuid references auth.users(id) on delete set null,
  add column if not exists reviewed_at timestamptz,
  add column if not exists review_note text not null default '' check (char_length(review_note) <= 1000);

alter table public.evermore_shared_album_entries alter column review_status set default 'pending';

drop policy if exists "Album members can view shared written entries" on public.evermore_shared_album_entries;
create policy "Members see approved entries and owners or authors see their own review items"
on public.evermore_shared_album_entries for select to authenticated
using (
  private.evermore_is_shared_album_member(album_id,(select auth.uid()))
  and (
    review_status = 'approved'
    or author_id = (select auth.uid())
    or private.evermore_is_shared_album_owner(album_id,(select auth.uid()))
  )
);

drop policy if exists "Contributors can add shared written entries" on public.evermore_shared_album_entries;
create policy "Contributors can submit shared written entries for review"
on public.evermore_shared_album_entries for insert to authenticated
with check (
  author_id = (select auth.uid())
  and review_status = 'pending'
  and private.evermore_can_write_shared_album(album_id,(select auth.uid()))
);

drop policy if exists "Authors or owners can edit shared written entries" on public.evermore_shared_album_entries;
create policy "Authors can edit pending entries and owners can edit album entries"
on public.evermore_shared_album_entries for update to authenticated
using (
  private.evermore_can_write_shared_album(album_id,(select auth.uid()))
  and (
    private.evermore_is_shared_album_owner(album_id,(select auth.uid()))
    or (author_id = (select auth.uid()) and review_status = 'pending')
  )
)
with check (
  private.evermore_can_write_shared_album(album_id,(select auth.uid()))
  and (
    private.evermore_is_shared_album_owner(album_id,(select auth.uid()))
    or (author_id = (select auth.uid()) and review_status = 'pending')
  )
);

-- Column-level grants prevent clients from self-approving submissions.
revoke insert, update on public.evermore_shared_album_entries from authenticated;
grant insert (album_id,author_id,title,story,memory_date,memory_type)
  on public.evermore_shared_album_entries to authenticated;
grant update (title,story,memory_date,memory_type)
  on public.evermore_shared_album_entries to authenticated;

create or replace function public.evermore_review_shared_album_entry(
  p_entry_id uuid,
  p_decision text,
  p_note text default ''
) returns boolean
language plpgsql security definer set search_path=pg_catalog,public,auth as $$
declare v_album_id uuid;
begin
  if auth.uid() is null then raise exception 'Authentication required'; end if;
  if p_decision not in ('approved','declined') then raise exception 'Decision must be approved or declined'; end if;
  select album_id into v_album_id
    from public.evermore_shared_album_entries
    where id=p_entry_id and review_status='pending';
  if not found then raise exception 'Pending entry not found'; end if;
  if not private.evermore_is_shared_album_owner(v_album_id,auth.uid()) then
    raise exception 'Only the album owner can review entries';
  end if;
  update public.evermore_shared_album_entries
    set review_status=p_decision,
        reviewed_by=auth.uid(),
        reviewed_at=now(),
        review_note=left(coalesce(p_note,''),1000)
    where id=p_entry_id and review_status='pending';
  if not found then raise exception 'Entry was already reviewed'; end if;
  return true;
end; $$;

create or replace function public.evermore_list_shared_album_members(p_album_id uuid)
returns table(user_id uuid,email text,role text,joined_at timestamptz)
language plpgsql security definer set search_path=pg_catalog,public,auth as $$
begin
  if auth.uid() is null then raise exception 'Authentication required'; end if;
  if not private.evermore_is_shared_album_owner(p_album_id,auth.uid()) then
    raise exception 'Only the album owner can manage members';
  end if;
  return query
    select m.user_id,u.email::text,m.role,m.joined_at
    from public.evermore_shared_album_members m
    left join auth.users u on u.id=m.user_id
    where m.album_id=p_album_id
    order by m.joined_at asc;
end; $$;

create or replace function public.evermore_set_shared_album_member_role(
  p_album_id uuid,p_user_id uuid,p_role text
) returns boolean
language plpgsql security definer set search_path=pg_catalog,public,auth as $$
begin
  if auth.uid() is null then raise exception 'Authentication required'; end if;
  if p_role not in ('viewer','contributor') then raise exception 'Invalid member role'; end if;
  if p_user_id=auth.uid() then raise exception 'The album owner cannot change their own owner access'; end if;
  if not private.evermore_is_shared_album_owner(p_album_id,auth.uid()) then
    raise exception 'Only the album owner can manage members';
  end if;
  update public.evermore_shared_album_members
    set role=p_role
    where album_id=p_album_id and user_id=p_user_id;
  if not found then raise exception 'Album member not found'; end if;
  return true;
end; $$;

create or replace function public.evermore_remove_shared_album_member(
  p_album_id uuid,p_user_id uuid
) returns boolean
language plpgsql security definer set search_path=pg_catalog,public,auth as $$
begin
  if auth.uid() is null then raise exception 'Authentication required'; end if;
  if p_user_id=auth.uid() then raise exception 'Use album ownership controls; owners cannot remove themselves here'; end if;
  if not private.evermore_is_shared_album_owner(p_album_id,auth.uid()) then
    raise exception 'Only the album owner can manage members';
  end if;
  delete from public.evermore_shared_album_members
    where album_id=p_album_id and user_id=p_user_id;
  if not found then raise exception 'Album member not found'; end if;
  return true;
end; $$;

revoke all on function public.evermore_review_shared_album_entry(uuid,text,text) from public,anon;
revoke all on function public.evermore_list_shared_album_members(uuid) from public,anon;
revoke all on function public.evermore_set_shared_album_member_role(uuid,uuid,text) from public,anon;
revoke all on function public.evermore_remove_shared_album_member(uuid,uuid) from public,anon;
grant execute on function public.evermore_review_shared_album_entry(uuid,text,text) to authenticated;
grant execute on function public.evermore_list_shared_album_members(uuid) to authenticated;
grant execute on function public.evermore_set_shared_album_member_role(uuid,uuid,text) to authenticated;
grant execute on function public.evermore_remove_shared_album_member(uuid,uuid) to authenticated;

comment on column public.evermore_shared_album_entries.review_status is 'Contributor submissions are pending by default; only album owners can approve or decline.';
