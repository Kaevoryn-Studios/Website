-- Move privileged implementations out of the exposed public API schema.
-- Their SECURITY DEFINER bodies already enforce auth.uid(), owner/invitee checks,
-- and a fixed search_path. Keep stable public RPC signatures as invoker wrappers.
alter function public.evermore_accept_album_invitation(uuid) set schema private;
alter function public.evermore_create_album_invitation(uuid,text,text) set schema private;
alter function public.evermore_list_album_invitations(uuid) set schema private;
alter function public.evermore_list_shared_album_members(uuid) set schema private;
alter function public.evermore_remove_shared_album_member(uuid,uuid) set schema private;
alter function public.evermore_review_shared_album_entry(uuid,text,text) set schema private;
alter function public.evermore_revoke_album_invitation(uuid) set schema private;
alter function public.evermore_revoke_album_invitation_by_id(uuid) set schema private;
alter function public.evermore_set_shared_album_member_role(uuid,uuid,text) set schema private;

grant usage on schema private to authenticated;
grant execute on function private.evermore_accept_album_invitation(uuid) to authenticated;
grant execute on function private.evermore_create_album_invitation(uuid,text,text) to authenticated;
grant execute on function private.evermore_list_album_invitations(uuid) to authenticated;
grant execute on function private.evermore_list_shared_album_members(uuid) to authenticated;
grant execute on function private.evermore_remove_shared_album_member(uuid,uuid) to authenticated;
grant execute on function private.evermore_review_shared_album_entry(uuid,text,text) to authenticated;
grant execute on function private.evermore_revoke_album_invitation(uuid) to authenticated;
grant execute on function private.evermore_revoke_album_invitation_by_id(uuid) to authenticated;
grant execute on function private.evermore_set_shared_album_member_role(uuid,uuid,text) to authenticated;

create function public.evermore_accept_album_invitation(p_token uuid)
returns uuid language sql security invoker set search_path='pg_catalog','public','auth'
as $$ select private.evermore_accept_album_invitation(p_token); $$;
create function public.evermore_create_album_invitation(p_album_id uuid,p_invited_email text,p_role text default 'viewer')
returns uuid language sql security invoker set search_path='pg_catalog','public','auth'
as $$ select private.evermore_create_album_invitation(p_album_id,p_invited_email,p_role); $$;
create function public.evermore_list_album_invitations(p_album_id uuid)
returns table(invitation_id uuid,invited_email text,role text,status text,expires_at timestamptz)
language sql security invoker set search_path='pg_catalog','public','auth'
as $$ select * from private.evermore_list_album_invitations(p_album_id); $$;
create function public.evermore_list_shared_album_members(p_album_id uuid)
returns table(user_id uuid,email text,role text,joined_at timestamptz)
language sql security invoker set search_path='pg_catalog','public','auth'
as $$ select * from private.evermore_list_shared_album_members(p_album_id); $$;
create function public.evermore_remove_shared_album_member(p_album_id uuid,p_user_id uuid)
returns boolean language sql security invoker set search_path='pg_catalog','public','auth'
as $$ select private.evermore_remove_shared_album_member(p_album_id,p_user_id); $$;
create function public.evermore_review_shared_album_entry(p_entry_id uuid,p_decision text,p_note text default '')
returns boolean language sql security invoker set search_path='pg_catalog','public','auth'
as $$ select private.evermore_review_shared_album_entry(p_entry_id,p_decision,p_note); $$;
create function public.evermore_revoke_album_invitation(p_token uuid)
returns boolean language sql security invoker set search_path='pg_catalog','public','auth'
as $$ select private.evermore_revoke_album_invitation(p_token); $$;
create function public.evermore_revoke_album_invitation_by_id(p_invitation_id uuid)
returns boolean language sql security invoker set search_path='pg_catalog','public','auth'
as $$ select private.evermore_revoke_album_invitation_by_id(p_invitation_id); $$;
create function public.evermore_set_shared_album_member_role(p_album_id uuid,p_user_id uuid,p_role text)
returns boolean language sql security invoker set search_path='pg_catalog','public','auth'
as $$ select private.evermore_set_shared_album_member_role(p_album_id,p_user_id,p_role); $$;

revoke all on function public.evermore_accept_album_invitation(uuid) from public,anon;
revoke all on function public.evermore_create_album_invitation(uuid,text,text) from public,anon;
revoke all on function public.evermore_list_album_invitations(uuid) from public,anon;
revoke all on function public.evermore_list_shared_album_members(uuid) from public,anon;
revoke all on function public.evermore_remove_shared_album_member(uuid,uuid) from public,anon;
revoke all on function public.evermore_review_shared_album_entry(uuid,text,text) from public,anon;
revoke all on function public.evermore_revoke_album_invitation(uuid) from public,anon;
revoke all on function public.evermore_revoke_album_invitation_by_id(uuid) from public,anon;
revoke all on function public.evermore_set_shared_album_member_role(uuid,uuid,text) from public,anon;
grant execute on function public.evermore_accept_album_invitation(uuid) to authenticated;
grant execute on function public.evermore_create_album_invitation(uuid,text,text) to authenticated;
grant execute on function public.evermore_list_album_invitations(uuid) to authenticated;
grant execute on function public.evermore_list_shared_album_members(uuid) to authenticated;
grant execute on function public.evermore_remove_shared_album_member(uuid,uuid) to authenticated;
grant execute on function public.evermore_review_shared_album_entry(uuid,text,text) to authenticated;
grant execute on function public.evermore_revoke_album_invitation(uuid) to authenticated;
grant execute on function public.evermore_revoke_album_invitation_by_id(uuid) to authenticated;
grant execute on function public.evermore_set_shared_album_member_role(uuid,uuid,text) to authenticated;
