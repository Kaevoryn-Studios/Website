from pathlib import Path
import re

sql=Path("supabase/migrations/20261226192200_evermore_album_rpc_security_invoker_wrappers.sql").read_text().lower()
base_sql=Path("supabase/migrations/20261226000400_create_evermore_shared_albums.sql").read_text().lower()
names=[
"evermore_accept_album_invitation","evermore_create_album_invitation",
"evermore_list_album_invitations","evermore_list_shared_album_members",
"evermore_remove_shared_album_member","evermore_review_shared_album_entry",
"evermore_revoke_album_invitation","evermore_revoke_album_invitation_by_id",
"evermore_set_shared_album_member_role"]
checks={
"all nine existing privileged implementations are moved to private schema":all(f"alter function public.{n}" in sql and f"set schema private" in sql for n in names),
"all nine public API wrappers are SECURITY INVOKER":all(re.search(rf"create function public\.{n}\b[\s\S]*?security invoker",sql) for n in names),
"all nine private functions remain callable by authenticated wrapper role":all(f"grant execute on function private.{n}" in sql for n in names),
"public wrappers revoke PUBLIC and anon execution":sql.count("from public,anon")==9,
"public wrappers grant authenticated execution":sql.count("to authenticated;")>=18,
"public API wrapper search paths are fixed":sql.count("set search_path='pg_catalog','public','auth'")==9,
"invitation table direct grants are revoked from browser roles":bool(re.search(r"revoke all on public\.[^;]*evermore_shared_album_invitations[^;]* from anon,authenticated;",base_sql)),
"invitation table has no direct RLS policy":not re.search(r"create policy [^;]+ on public\.evermore_shared_album_invitations",base_sql),
"invitation creation checks album ownership":"private.evermore_is_shared_album_owner(p_album_id,auth.uid())" in base_sql,
"invitation acceptance checks expiry and invited email":"expires_at>now()" in base_sql and "v_email<>v_invitation.invited_email" in base_sql,
"invitation revocation checks album ownership":"private.evermore_is_shared_album_owner(i.album_id,auth.uid())" in base_sql,
}
for k,v in checks.items(): print(("PASS" if v else "FAIL")+": "+k)
if not all(checks.values()): raise SystemExit(1)
