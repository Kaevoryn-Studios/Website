-- EVERMORE shared-album family review workflow.
-- Existing shared entries remain visible as approved; new entries wait for owner review.
alter table public.evermore_shared_album_entries
  add column if not exists review_status text not null default 'pending'
  check (review_status in ('pending','approved','needs_changes'));
update public.evermore_shared_album_entries
set review_status='approved'
where review_status='pending' and created_at < now();

drop policy if exists "Album members can view shared written entries" on public.evermore_shared_album_entries;
create policy "Album members can view approved or reviewable entries"
on public.evermore_shared_album_entries for select to authenticated
using (
  private.evermore_is_shared_album_member(album_id,(select auth.uid()))
  and (
    review_status='approved'
    or private.evermore_can_write_shared_album(album_id,(select auth.uid()))
    or private.evermore_is_shared_album_owner(album_id,(select auth.uid()))
  )
);

drop policy if exists "Contributors can add shared written entries" on public.evermore_shared_album_entries;
create policy "Contributors submit entries for owner review"
on public.evermore_shared_album_entries for insert to authenticated
with check (
  author_id=(select auth.uid())
  and review_status='pending'
  and private.evermore_can_write_shared_album(album_id,(select auth.uid()))
);

drop policy if exists "Authors or owners can edit shared written entries" on public.evermore_shared_album_entries;
create policy "Authors edit pending entries; owners manage all entries"
on public.evermore_shared_album_entries for update to authenticated
using (
  private.evermore_can_write_shared_album(album_id,(select auth.uid()))
  and (
    private.evermore_is_shared_album_owner(album_id,(select auth.uid()))
    or (author_id=(select auth.uid()) and review_status='pending')
  )
)
with check (
  private.evermore_can_write_shared_album(album_id,(select auth.uid()))
  and (
    private.evermore_is_shared_album_owner(album_id,(select auth.uid()))
    or (author_id=(select auth.uid()) and review_status='pending')
  )
);

create or replace function public.evermore_review_shared_album_entry(p_entry_id uuid,p_decision text)
returns boolean
language plpgsql security definer set search_path=pg_catalog,public,auth as $$
declare v_album_id uuid;
begin
  if auth.uid() is null then raise exception 'Authentication required'; end if;
  if p_decision not in ('approved','needs_changes') then raise exception 'Invalid review decision'; end if;
  select album_id into v_album_id from public.evermore_shared_album_entries where id=p_entry_id;
  if v_album_id is null then raise exception 'Entry not found'; end if;
  if not private.evermore_is_shared_album_owner(v_album_id,auth.uid()) then
    raise exception 'Only the album owner can review shared entries';
  end if;
  update public.evermore_shared_album_entries set review_status=p_decision where id=p_entry_id;
  return true;
end; $$;
revoke all on function public.evermore_review_shared_album_entry(uuid,text) from public,anon;
grant execute on function public.evermore_review_shared_album_entry(uuid,text) to authenticated;
comment on column public.evermore_shared_album_entries.review_status is 'Owner-reviewed publication state: pending, approved, or needs_changes.';