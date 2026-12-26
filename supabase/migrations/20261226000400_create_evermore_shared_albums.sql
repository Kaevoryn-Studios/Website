-- EVERMORE shared written-memory albums. Media and legacy transfer remain disabled.
create table if not exists public.evermore_shared_albums (
 id uuid primary key default gen_random_uuid(),
 owner_id uuid not null references auth.users(id) on delete cascade,
 title text not null check (char_length(title) between 1 and 120),
 description text not null default '' check (char_length(description) <= 1000),
 created_at timestamptz not null default now()
);
create table if not exists public.evermore_shared_album_members (
 album_id uuid not null references public.evermore_shared_albums(id) on delete cascade,
 user_id uuid not null references auth.users(id) on delete cascade,
 role text not null check (role in ('viewer','contributor')),
 joined_at timestamptz not null default now(),
 primary key (album_id,user_id)
);
create table if not exists public.evermore_shared_album_invitations (
 id uuid primary key default gen_random_uuid(),
 album_id uuid not null references public.evermore_shared_albums(id) on delete cascade,
 invited_email text not null check (char_length(invited_email) between 3 and 254),
 role text not null check (role in ('viewer','contributor')),
 token uuid not null unique default gen_random_uuid(),
 status text not null default 'pending' check (status in ('pending','accepted','revoked')),
 created_by uuid not null references auth.users(id),
 created_at timestamptz not null default now(),
 expires_at timestamptz not null default (now() + interval '7 days'),
 accepted_at timestamptz, revoked_at timestamptz
);
create table if not exists public.evermore_shared_album_entries (
 id uuid primary key default gen_random_uuid(),
 album_id uuid not null references public.evermore_shared_albums(id) on delete cascade,
 author_id uuid not null references auth.users(id) on delete cascade,
 title text not null check (char_length(title) between 1 and 120),
 story text not null default '' check (char_length(story) <= 10000),
 memory_date date,
 memory_type text not null default 'story' check (memory_type in ('story','letter','tribute','favorite_saying','milestone','other')),
 created_at timestamptz not null default now()
);
alter table public.evermore_shared_albums enable row level security;
alter table public.evermore_shared_album_members enable row level security;
alter table public.evermore_shared_album_invitations enable row level security;
alter table public.evermore_shared_album_entries enable row level security;

create or replace function private.evermore_is_shared_album_member(p_album_id uuid,p_user_id uuid)
returns boolean language sql stable security definer set search_path=pg_catalog,public
as $$ select exists(select 1 from public.evermore_shared_albums a where a.id=p_album_id and a.owner_id=p_user_id)
 or exists(select 1 from public.evermore_shared_album_members m where m.album_id=p_album_id and m.user_id=p_user_id); $$;
create or replace function private.evermore_can_write_shared_album(p_album_id uuid,p_user_id uuid)
returns boolean language sql stable security definer set search_path=pg_catalog,public
as $$ select exists(select 1 from public.evermore_shared_albums a where a.id=p_album_id and a.owner_id=p_user_id)
 or exists(select 1 from public.evermore_shared_album_members m where m.album_id=p_album_id and m.user_id=p_user_id and m.role='contributor'); $$;
create or replace function private.evermore_is_shared_album_owner(p_album_id uuid,p_user_id uuid)
returns boolean language sql stable security definer set search_path=pg_catalog,public
as $$ select exists(select 1 from public.evermore_shared_albums a where a.id=p_album_id and a.owner_id=p_user_id); $$;
revoke all on function private.evermore_is_shared_album_member(uuid,uuid) from public,anon;
revoke all on function private.evermore_can_write_shared_album(uuid,uuid) from public,anon;
revoke all on function private.evermore_is_shared_album_owner(uuid,uuid) from public,anon;
grant usage on schema private to authenticated;
grant execute on function private.evermore_is_shared_album_member(uuid,uuid) to authenticated;
grant execute on function private.evermore_can_write_shared_album(uuid,uuid) to authenticated;
grant execute on function private.evermore_is_shared_album_owner(uuid,uuid) to authenticated;
revoke all on public.evermore_shared_albums,public.evermore_shared_album_members,public.evermore_shared_album_invitations,public.evermore_shared_album_entries from anon,authenticated;
grant select,insert,update,delete on public.evermore_shared_albums to authenticated;
grant select on public.evermore_shared_album_members to authenticated;
grant select,insert,update,delete on public.evermore_shared_album_entries to authenticated;

create policy "Album members can view shared albums" on public.evermore_shared_albums for select to authenticated using (private.evermore_is_shared_album_member(id,(select auth.uid())));
create policy "Users can create their own shared albums" on public.evermore_shared_albums for insert to authenticated with check (owner_id=(select auth.uid()));
create policy "Owners can update shared album details" on public.evermore_shared_albums for update to authenticated using (owner_id=(select auth.uid())) with check (owner_id=(select auth.uid()));
create policy "Owners can delete shared albums" on public.evermore_shared_albums for delete to authenticated using (owner_id=(select auth.uid()));
create policy "Album members can view membership roles" on public.evermore_shared_album_members for select to authenticated using (private.evermore_is_shared_album_member(album_id,(select auth.uid())));
-- Invitations have no direct table grants or RLS policies; RPCs are the only access path.
create policy "Album members can view shared written entries" on public.evermore_shared_album_entries for select to authenticated using (private.evermore_is_shared_album_member(album_id,(select auth.uid())));
create policy "Contributors can add shared written entries" on public.evermore_shared_album_entries for insert to authenticated with check (author_id=(select auth.uid()) and private.evermore_can_write_shared_album(album_id,(select auth.uid())));
create policy "Authors or owners can edit shared written entries" on public.evermore_shared_album_entries for update to authenticated using (private.evermore_can_write_shared_album(album_id,(select auth.uid())) and (author_id=(select auth.uid()) or private.evermore_is_shared_album_owner(album_id,(select auth.uid())))) with check (private.evermore_can_write_shared_album(album_id,(select auth.uid())) and (author_id=(select auth.uid()) or private.evermore_is_shared_album_owner(album_id,(select auth.uid()))));
create policy "Authors or owners can delete shared written entries" on public.evermore_shared_album_entries for delete to authenticated using (private.evermore_can_write_shared_album(album_id,(select auth.uid())) and (author_id=(select auth.uid()) or private.evermore_is_shared_album_owner(album_id,(select auth.uid()))));

create or replace function public.evermore_create_album_invitation(p_album_id uuid,p_invited_email text,p_role text default 'viewer') returns uuid
language plpgsql security definer set search_path=pg_catalog,public,auth as $$
declare v_token uuid;
begin
 if auth.uid() is null then raise exception 'Authentication required'; end if;
 if p_role not in ('viewer','contributor') then raise exception 'Invalid album role'; end if;
 if p_invited_email is null or length(trim(p_invited_email))<3 or length(trim(p_invited_email))>254 then raise exception 'Valid invite email required'; end if;
 if not private.evermore_is_shared_album_owner(p_album_id,auth.uid()) then raise exception 'Only the album owner can invite members'; end if;
 insert into public.evermore_shared_album_invitations(album_id,invited_email,role,created_by) values(p_album_id,lower(trim(p_invited_email)),p_role,auth.uid()) returning token into v_token;
 return v_token;
end; $$;
create or replace function public.evermore_accept_album_invitation(p_token uuid) returns uuid
language plpgsql security definer set search_path=pg_catalog,public,auth as $$
declare v_invitation public.evermore_shared_album_invitations%rowtype; v_email text;
begin
 if auth.uid() is null then raise exception 'Authentication required'; end if;
 select lower(email) into v_email from auth.users where id=auth.uid();
 select * into v_invitation from public.evermore_shared_album_invitations where token=p_token and status='pending' and expires_at>now() for update;
 if not found then raise exception 'Invitation is invalid, expired, or already used'; end if;
 if v_email is null or v_email<>v_invitation.invited_email then raise exception 'Sign in with the invited email address'; end if;
 insert into public.evermore_shared_album_members(album_id,user_id,role) values(v_invitation.album_id,auth.uid(),v_invitation.role) on conflict(album_id,user_id) do update set role=excluded.role;
 update public.evermore_shared_album_invitations set status='accepted',accepted_at=now() where id=v_invitation.id;
 return v_invitation.album_id;
end; $$;
create or replace function public.evermore_revoke_album_invitation(p_token uuid) returns boolean
language plpgsql security definer set search_path=pg_catalog,public,auth as $$
begin
 if auth.uid() is null then raise exception 'Authentication required'; end if;
 update public.evermore_shared_album_invitations i set status='revoked',revoked_at=now() where i.token=p_token and i.status='pending' and private.evermore_is_shared_album_owner(i.album_id,auth.uid());
 if not found then raise exception 'Pending invitation not found or not owned by this account'; end if;
 return true;
end; $$;
revoke all on function public.evermore_create_album_invitation(uuid,text,text) from public,anon;
revoke all on function public.evermore_accept_album_invitation(uuid) from public,anon;
revoke all on function public.evermore_revoke_album_invitation(uuid) from public,anon;
grant execute on function public.evermore_create_album_invitation(uuid,text,text) to authenticated;
grant execute on function public.evermore_accept_album_invitation(uuid) to authenticated;
grant execute on function public.evermore_revoke_album_invitation(uuid) to authenticated;
comment on table public.evermore_shared_albums is 'Shared text-only family albums. Media uploads and legacy account transfer are not enabled.';
comment on table public.evermore_shared_album_invitations is 'Private one-time email-bound invitation tokens; inaccessible directly to API roles.';
comment on table public.evermore_shared_album_entries is 'Written entries only; access is enforced by album membership and role.';
create or replace function public.evermore_list_album_invitations(p_album_id uuid)
returns table(invitation_id uuid,invited_email text,role text,status text,expires_at timestamptz)
language plpgsql security definer set search_path=pg_catalog,public,auth as $$
begin
 if auth.uid() is null then raise exception 'Authentication required'; end if;
 if not private.evermore_is_shared_album_owner(p_album_id,auth.uid()) then raise exception 'Only the album owner can view invitations'; end if;
 return query select i.id,i.invited_email,i.role,i.status,i.expires_at
 from public.evermore_shared_album_invitations i where i.album_id=p_album_id order by i.created_at desc;
end; $$;
create or replace function public.evermore_revoke_album_invitation_by_id(p_invitation_id uuid)
returns boolean language plpgsql security definer set search_path=pg_catalog,public,auth as $$
begin
 if auth.uid() is null then raise exception 'Authentication required'; end if;
 update public.evermore_shared_album_invitations i set status='revoked',revoked_at=now()
 where i.id=p_invitation_id and i.status='pending'
 and private.evermore_is_shared_album_owner(i.album_id,auth.uid());
 if not found then raise exception 'Pending invitation not found or not owned by this account'; end if;
 return true;
end; $$;
revoke all on function public.evermore_list_album_invitations(uuid) from public,anon;
revoke all on function public.evermore_revoke_album_invitation_by_id(uuid) from public,anon;
grant execute on function public.evermore_list_album_invitations(uuid) to authenticated;
grant execute on function public.evermore_revoke_album_invitation_by_id(uuid) to authenticated;
