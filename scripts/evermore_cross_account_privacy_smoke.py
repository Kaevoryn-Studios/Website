#!/usr/bin/env python3
"""Static CI guardrails for EVERMORE cross-account privacy boundaries.

These checks inspect repository policy definitions. They are not a substitute
for live two-account integration tests or an independent security assessment.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
vault = (ROOT / "supabase/migrations/20261226000200_create_evermore_text_vault.sql").read_text(encoding="utf-8").lower()
albums = (ROOT / "supabase/migrations/20261226000400_create_evermore_shared_albums.sql").read_text(encoding="utf-8").lower()
review = (ROOT / "supabase/migrations/20261226000500_evermore_family_review_and_legacy_controls.sql").read_text(encoding="utf-8").lower()
tree = (ROOT / "supabase/migrations/20261226000700_evermore_private_family_tree.sql").read_text(encoding="utf-8").lower()
reservation = (ROOT / "supabase/migrations/20261227230000_evermore_media_authorization_reservations.sql").read_text(encoding="utf-8").lower()
edge = (ROOT / "supabase/functions/evermore-media-reservation/index.ts").read_text(encoding="utf-8").lower()


def require(ok, message):
    if not ok:
        raise SystemExit(f"FAIL: {message}")
    print(f"PASS: {message}")


# Private text vault: owner identity is enforced by the database, not the UI.
require(vault.count("owner_id = (select auth.uid())") >= 6,
        "text collections and memories bind reads/writes/deletes to auth.uid()")
require("with check (owner_id = (select auth.uid())" in vault,
        "text-vault inserts and updates cannot assign another account as owner")
require("c.owner_id = (select auth.uid())" in vault,
        "memory rows cannot be attached to another account's collection")
require(vault.count("enable row level security") == 2,
        "both text-vault tables retain row-level security")

# Private family tree: one account cannot enumerate or mutate another account's tree.
require("using (owner_id=(select auth.uid()))" in tree and
        "with check (owner_id=(select auth.uid()))" in tree,
        "family-tree access is restricted to the authenticated owner")
require("revoke all on public.evermore_family_tree_people from anon,public" in tree,
        "family-tree table denies anonymous and public privileges")

# Shared albums: membership is not equivalent to ownership or contributor access.
require("private.evermore_is_shared_album_member(id,(select auth.uid()))" in albums,
        "album reads require current owner/member relationship")
require("private.evermore_can_write_shared_album(album_id,(select auth.uid()))" in albums,
        "entry writes require owner or contributor role")
require("review_status = 'approved'" in review and
        "author_id = (select auth.uid())" in review and
        "private.evermore_is_shared_album_owner(album_id,(select auth.uid()))" in review,
        "pending entries are visible only to their author and album owner")
require("review_status = 'pending'" in review and
        "author_id = (select auth.uid())" in review,
        "contributors cannot submit entries as another account or self-approve")
require("revoke insert, update on public.evermore_shared_album_entries from authenticated" in review,
        "column-level grants prevent clients from changing review decisions")
require("grant insert (album_id,author_id,title,story,memory_date,memory_type)" in review,
        "contributors receive only the intended submission columns")
require(any("revoke all on" in line and "public.evermore_shared_album_invitations" in line and "from anon,authenticated" in line
             for line in albums.splitlines()),
        "invitation emails and bearer tokens are not directly accessible to browser roles")
require(not any("create policy" in line and "on public.evermore_shared_album_invitations" in line
             for line in albums.splitlines()),
        "invitation table has no direct browser RLS policy")

# Reservation boundary: current authorization and identity must be checked server-side.
require("z.authorized_user_id = p_actor_id" in reservation and
        "z.authorization_status = 'authorized'" in reservation,
        "reservation requires explicit authorization for this exact actor and asset")
require("private.is_infinity_family_member(z.family_id, p_actor_id)" in reservation,
        "reservation rechecks membership in the exact family")
require("z.owner_id = a.owner_id" in reservation and
        "z.permission_request_id = a.permission_request_id" in reservation and
        "p.withdrawn_at is null" in reservation,
        "reservation binds authorization to the asset owner and live permission request")
require("to service_role" in reservation and
        "from public, anon, authenticated" in reservation,
        "reservation internals remain unavailable to browser roles")
require("auth.getuser(accesstoken)" in edge and
        "p_actor_id: actor.id" in edge,
        "Edge Function derives actor identity from a verified bearer token")
require("object.keys(body).length !== 1" in edge and
        "typeof body.asset_id !== \"string\"" in edge,
        "client request cannot supply an actor or owner identity")
require("upload_url_created: false" in edge and
        "createsigneduploadurl" not in edge,
        "reservation endpoint does not issue a media upload URL")

print("EVERMORE cross-account privacy guardrails passed.")
