from pathlib import Path

migration = Path("supabase/migrations/20261227230000_evermore_media_authorization_reservations.sql").read_text(encoding="utf-8").lower()
function = Path("supabase/functions/evermore-media-reservation/index.ts").read_text(encoding="utf-8").lower()
docs = Path("docs/evermore-media-reservation-service.md").read_text(encoding="utf-8").lower()

checks = {
    "asset authorization is per-asset and family-scoped": "private.evermore_media_authorizations" in migration and "asset_id uuid primary key" in migration and "family_id uuid not null" in migration,
    "authorization defaults to pending and supports revocation": "default 'pending'" in migration and "'authorized','revoked'" in migration,
    "approval requires basis, evidence, reviewer, and timestamp": "authorization_basis is not null" in migration and "evidence_reference is not null" in migration and "authorized_by is not null" in migration and "authorized_by <> authorized_user_id" in migration and "authorized_at is not null" in migration,
    "reservation table stores only token hashes": "token_hash text not null unique" in migration and "token_hash ~ '^[0-9a-f]{64}$'" in migration,
    "both new tables enable RLS and deny browser roles": migration.count("enable row level security") == 2 and "revoke all on table private.evermore_media_authorizations from public, anon, authenticated" in migration and "revoke all on table private.evermore_media_upload_reservations from public, anon, authenticated" in migration,
    "trusted server role can execute the private function": "grant execute on function private.evermore_create_media_upload_reservation(uuid,uuid,text)\n  to service_role" in migration,
    "public wrapper is invoker and service-role only": "security invoker" in migration and "grant execute on function public.evermore_create_media_upload_reservation(uuid,uuid,text)" in migration,
    "database function checks current family membership": "private.is_infinity_family_member(z.family_id, p_actor_id)" in migration,
    "database function checks asset authorization and permission scope": "z.authorization_status = 'authorized'" in migration and "z.scope = p.permission_type" in migration,
    "database function checks ownership and withdrawal": "z.owner_id = a.owner_id" in migration and "p.owner_id = a.owner_id" in migration and "p.withdrawn_at is null" in migration,
    "reservation is ten minutes and only one active per asset": "interval '10 minutes'" in migration and "where status = 'issued'" in migration,
    "audit event is part of reservation transaction": "'intake_reserved'" in migration and "no upload url created" in migration,
    "function verifies the bearer token with Supabase Auth": "auth.getuser(accesstoken)" in function,
    "function parses bearer tokens using whitespace correctly": "authorization.match(/^bearer\\s+(.+)$/i)" in function,
    "function requires confirmed email": "actor.email_confirmed_at" in function,
    "actor identity comes from verified auth user": "p_actor_id: actor.id" in function,
    "token is random and only hash is sent to database": "crypto.getrandomvalues" in function and "crypto.subtle.digest" in function and "p_token_hash: tokenhash" in function,
    "request accepts only asset_id": "object.keys(body).length !== 1" in function and "typeof body.asset_id !== \"string\"" in function,
    "request body is streamed with a hard byte limit": "readlimitedbody(req, 2048)" in function and "reader.cancel()" in function and "req.text()" not in function,
    "function returns no upload URL": "upload_url_created: false" in function and "createsigneduploadurl" not in function and "uploadtosignedurl" not in function,
    "service-role key stays server-side": "deno.env.get(\"supabase_service_role_key\")" in function and "service_role_key" not in function.split("return json(201", 1)[-1],
    "docs clearly state no upload feature is enabled": "this is not an upload feature" in docs and "does not create a storage signed upload url" in docs,
}
for label, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + label)
if not all(checks.values()):
    raise SystemExit(1)
