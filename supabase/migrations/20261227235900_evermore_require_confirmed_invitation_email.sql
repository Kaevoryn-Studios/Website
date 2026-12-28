-- Require the invitation recipient to have a provider-confirmed email.
-- Email equality alone is insufficient: unverified addresses must not receive family access.
create or replace function private.evermore_accept_album_invitation(p_token uuid)
returns uuid
language plpgsql
security definer
set search_path = 'pg_catalog', 'public', 'auth'
as $function$
declare
  v_invitation public.evermore_shared_album_invitations%rowtype;
  v_email text;
  v_email_confirmed_at timestamptz;
begin
  if auth.uid() is null then
    raise exception 'Authentication required';
  end if;

  select lower(email), email_confirmed_at
    into v_email, v_email_confirmed_at
    from auth.users
   where id = auth.uid();

  if v_email is null or v_email_confirmed_at is null then
    raise exception 'Confirm your account email before accepting an invitation';
  end if;

  select *
    into v_invitation
    from public.evermore_shared_album_invitations
   where token = p_token
     and status = 'pending'
     and expires_at > now()
   for update;

  if not found then
    raise exception 'Invitation is invalid, expired, or already used';
  end if;

  if v_email <> v_invitation.invited_email then
    raise exception 'Sign in with the confirmed invited email address';
  end if;

  insert into public.evermore_shared_album_members(album_id, user_id, role)
  values (v_invitation.album_id, auth.uid(), v_invitation.role)
  on conflict (album_id, user_id)
  do update set role = excluded.role;

  update public.evermore_shared_album_invitations
     set status = 'accepted',
         accepted_at = now()
   where id = v_invitation.id;

  return v_invitation.album_id;
end;
$function$;

revoke all on function private.evermore_accept_album_invitation(uuid) from public, anon;
grant execute on function private.evermore_accept_album_invitation(uuid) to authenticated;
