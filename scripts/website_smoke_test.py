#!/usr/bin/env python3
"""Static regression checks for the multi-page Kaevoryn Studios website."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import re

ROOT = Path(__file__).resolve().parents[1]
pages = sorted(ROOT.rglob("*.html"))
excluded = {".git", ".github"}
pages = [p for p in pages if not any(part in excluded for part in p.parts)]

class Probe(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids=[]; self.links=[]; self.text=[]
    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs)
        if attrs.get("id"): self.ids.append(attrs["id"])
        href=attrs.get("href","")
        if href and not href.startswith(("http://","https://","mailto:","tel:","javascript:")):
            self.links.append(href)
    def handle_data(self, data): self.text.append(data)

probes={}
for path in pages:
    parser=Probe()
    parser.feed(path.read_text(encoding="utf-8"))
    duplicates=sorted({x for x in parser.ids if parser.ids.count(x)>1})
    if duplicates: raise SystemExit(f"FAIL: duplicate IDs in {path}: {duplicates}")
    probes[path]=parser

def require(ok,msg):
    if not ok: raise SystemExit(f"FAIL: {msg}")
    print(f"PASS: {msg}")

index=(ROOT/"index.html").read_text(encoding="utf-8")
for href in ("projects.html","explore.html","vision.html","invitation.html","contact.html"):
    require(f'href="{href}"' in index, f"homepage links to {href}")
portal_cards = re.findall(r'<a class="portal-card" href="([^"]+)"', index)
require(len(portal_cards) >= 6, f"homepage has at least six clickable portal cards (found {len(portal_cards)})")
require(len(set(portal_cards)) == len(portal_cards), "homepage portal cards have distinct destinations")
for destination in ("parks.html", "shows.html", "infinity-guest-app.html"):
    require(destination in portal_cards, f"homepage portal cards include {destination}")
require('aria-label="Primary navigation"' in index and 'class="skip-link"' in index, "homepage navigation and skip link are accessible")
require('name="viewport"' in index and 'property="og:title"' in index, "homepage has viewport and social metadata")

required_files = ["projects.html","explore.html","vision.html","invitation.html","contact.html","games.html","worlds.html","music.html","shows.html","films.html","software.html"]
for name in required_files:
    require((ROOT/name).is_file(), f"dedicated page exists: {name}")
for path, parser in probes.items():
    missing=[]
    for href in parser.links:
        if href.startswith("#"):
            if href[1:] not in parser.ids: missing.append(href)
        elif href and not href.startswith(("http://","https://","mailto:","tel:","javascript:")):
            target=(path.parent/urlsplit(href).path).resolve()
            if not target.exists(): missing.append(href)
    require(not missing, f"local links resolve in {path.relative_to(ROOT)} (missing: {missing})")

invitation=(ROOT/"invitation.html").read_text(encoding="utf-8")
for phrase in ("KAEVORYN STUDIOS","GOLDEN INVITATION","ACCESS TO THE IMPOSSIBLE","CREATE THE IMPOSSIBLE","Create the Impossible — starting with the person who dreamed it.","DREAMER ACCESS","WHAT WILL YOU DREAM INTO EXISTENCE?"):
    require(phrase in invitation, f"canonical Golden Invitation wording is present: {phrase}")
explore=(ROOT/"explore.html").read_text(encoding="utf-8")
for status in ("Concept","Exploring","Prototype","Planned","In Development","Released","Future"):
    require(status in explore, f"official status key includes {status}")
for project in ("infinity-vision-ai.html","escape-from-the-nightmare-forge.html","infinity-motion-studio.html"):
    require((ROOT/"projects"/project).is_file(), f"existing project page is preserved: {project}")

# Park-wide guest experience regression coverage.
for name in ("parks.html","interactive-maps.html","infinity-worlds.html","infinity-companion.html","infinity-experience-center.html","infinity-underground.html","infinity-passport.html","wilds.html"):
    require((ROOT/name).is_file(), f"park experience page exists: {name}")
for name, phrases in {
    "infinity-worlds.html": ("Start ride preview", "Play next show scene", "Say hello", "Underground"),
    "infinity-companion.html": ("SAVE MY PLAN", "CLEAR CHECKLIST", "infinityCompanion.plan.v1"),
    "infinity-experience-center.html": ("Add to my day", "accessibleRoute", "Save comfort preferences", "infinityExperiencePlan.v1", "infinityVRComfort.v1"),
    "infinity-passport.html": ("Collect stamp", "infinityPassport.v1", "Reset collection"),
    "wilds.html": ("EXPLORE NEARBY", "ENTER THE PARK", "ENTER VR", "vendor/three.min.js"),
}.items():
    source = (ROOT/name).read_text(encoding="utf-8")
    for phrase in phrases:
        require(phrase in source, f"{name} preserves expected guest feature: {phrase}")

# Every major park destination shares the same guest-navigation destinations.
guest_nav_pages = ("index.html","parks.html","interactive-maps.html","infinity-worlds.html","infinity-companion.html","infinity-experience-center.html","guest-services.html","infinity-passport.html")
guest_nav_links = ("index.html","parks.html","interactive-maps.html","infinity-worlds.html","infinity-experience-center.html","infinity-companion.html","infinity-passport.html","guest-services.html","wilds.html")
for name in guest_nav_pages:
    source = (ROOT/name).read_text(encoding="utf-8")
    nav_match = re.search(r"<nav\b[^>]*>[\s\S]*?</nav>", source, re.I)
    require(nav_match is not None, f"{name} has a guest navigation region")
    nav = nav_match.group(0)
    for href in guest_nav_links:
        require(f'href="{href}"' in nav, f"{name} guest navigation links to {href}")
    require(nav.count('aria-current="page"') == 1, f"{name} identifies exactly one current page")

# Passport, companion, itinerary, and VR preferences intentionally use separate versioned keys.
passport_source = (ROOT/"infinity-passport.html").read_text(encoding="utf-8")
companion_source = (ROOT/"infinity-companion.html").read_text(encoding="utf-8")
center_source = (ROOT/"infinity-experience-center.html").read_text(encoding="utf-8")
require("kaevoryn.infinityPassport.v1" in passport_source, "existing Infinity Passport storage key is preserved")
require("kaevoryn.infinityCompanion.plan.v1" in companion_source, "existing Infinity Companion plan storage key is preserved")
require("kaevoryn.infinityExperiencePlan.v1" in center_source, "Experience Center itinerary storage key is versioned and separate")
require("kaevoryn.infinityVRComfort.v1" in center_source, "VR comfort preferences use a versioned local key")

print(f"Static checks completed for {len(pages)} HTML pages.")

# EVERMORE privacy, permission, and text-only memory experiences.
permission_migration = ROOT/"supabase/migrations/20261226000300_create_evermore_permission_requests.sql"
require(permission_migration.is_file(), "EVERMORE permission-request migration exists")
permission_sql = permission_migration.read_text(encoding="utf-8").lower()
for phrase in (
    "alter table public.evermore_permission_requests enable row level security",
    "owners can view their own evermore permission requests",
    "owners can submit their own evermore permission requests",
    "owners can withdraw their own submitted evermore requests",
    "grant select on public.evermore_permission_requests to authenticated",
    "grant update (status, withdrawn_at)",
    "status = 'withdrawn'",
    "status = 'submitted'",
):
    require(phrase in permission_sql, f"EVERMORE permission migration includes safeguard: {phrase}")
require("grant delete" not in permission_sql, "EVERMORE permission requests cannot be deleted by signed-in owners")
require("to anon" not in permission_sql, "EVERMORE permission requests grant no anonymous access")
require("storage.objects" not in permission_sql and "create policy" in permission_sql, "EVERMORE permission requests do not open media storage")
require("not proof of legal authority or consent" in permission_sql, "EVERMORE permission schema documents its legal limitation")

evermore = (ROOT/"evermore-vault.html").read_text(encoding="utf-8")
for phrase in ("id=\"privacy-center\"", "Life Story Timeline", "Memory Cinema", "START A FAMILY INTERVIEW",
               "Private family albums", "Legacy Vault Controls", "Open Shared Family Albums"):
    require(phrase in evermore, f"EVERMORE includes expected privacy or memory feature: {phrase}")
require('type="file"' not in evermore, "EVERMORE Vault has no media file upload input")
shared_migration = ROOT/"supabase/migrations/20261226000400_create_evermore_shared_albums.sql"
require(shared_migration.is_file(), "EVERMORE shared-album migration exists")
shared_sql = shared_migration.read_text(encoding="utf-8").lower()
for phrase in ("enable row level security", "evermore_is_shared_album_member", "evermore_can_write_shared_album", "evermore_create_album_invitation", "evermore_accept_album_invitation", "evermore_revoke_album_invitation", "expires_at", "invited_email"):
    require(phrase in shared_sql, f"EVERMORE shared-album migration includes safeguard: {phrase}")
require("grant insert on public.evermore_shared_album_members" not in shared_sql, "members cannot self-enroll by direct table insert")
require("grant select,insert,update,delete on public.evermore_shared_album_invitations" not in shared_sql, "invitation tokens have no direct API table access")
require("storage.objects" not in shared_sql, "shared albums do not open media storage")
require("evermore_list_album_invitations" in shared_sql and "evermore_revoke_album_invitation_by_id" in shared_sql, "owners can review and revoke invitations")
shared_page = (ROOT/"evermore-family-albums.html").read_text(encoding="utf-8")
for phrase in ("evermore_create_album_invitation", "evermore_accept_album_invitation", "evermore_list_album_invitations", "evermore_revoke_album_invitation_by_id", "viewer", "contributor", "Privacy boundaries"):
    require(phrase in shared_page, f"EVERMORE shared-album page includes: {phrase}")
require('type="file"' not in shared_page, "shared family albums accept no media uploads")


# EVERMORE Family Review Center and owner-controlled legacy access.
review_migration = ROOT/"supabase/migrations/20261226000500_evermore_family_review_and_legacy_controls.sql"
require(review_migration.is_file(), "EVERMORE family review and legacy-controls migration exists")
review_sql = review_migration.read_text(encoding="utf-8").lower()
for phrase in (
    "review_status text not null default 'approved'",
    "alter column review_status set default 'pending'",
    "members see approved entries and owners or authors see their own review items",
    "evermore_review_shared_album_entry",
    "evermore_list_shared_album_members",
    "evermore_set_shared_album_member_role",
    "evermore_remove_shared_album_member",
    "revoke insert, update on public.evermore_shared_album_entries from authenticated",
    "grant execute on function public.evermore_review_shared_album_entry",
):
    require(phrase in review_sql, f"EVERMORE review migration includes safeguard: {phrase}")
require("storage.objects" not in review_sql, "EVERMORE review migration does not open media storage")
review_page = (ROOT/"evermore-family-review.html").read_text(encoding="utf-8")
for phrase in ("Family Review Center", "evermore_review_shared_album_entry", "evermore_list_shared_album_members", "evermore_set_shared_album_member_role", "evermore_remove_shared_album_member", "APPROVE", "DECLINE", "REMOVE ACCESS", "Legacy boundaries"):
    require(phrase in review_page, f"EVERMORE Family Review Center includes: {phrase}")
require('type="file"' not in review_page, "EVERMORE Family Review Center has no media upload controls")
shared_page = (ROOT/"evermore-family-albums.html").read_text(encoding="utf-8")
require("evermore-family-review.html" in shared_page, "Shared Family Albums links owners to the Family Review Center")
require("review_status" in shared_page and "submitted for owner review" in shared_page.lower(), "Shared Family Albums explains pending owner review")
vault_page = (ROOT/"evermore-vault.html").read_text(encoding="utf-8")
require("evermore-family-review.html" in vault_page, "Memory Vault links to Family Review Center")

# Moderation notes are intentionally not selectable by ordinary album members.
private_notes_migration = ROOT/"supabase/migrations/20261226000600_evermore_private_review_notes.sql"
require(private_notes_migration.is_file(), "EVERMORE private review-note migration exists")
private_notes_sql = private_notes_migration.read_text(encoding="utf-8").lower()
require("revoke select on public.evermore_shared_album_entries from authenticated" in private_notes_sql, "EVERMORE revokes broad entry SELECT before column grants")
require("review_note" not in private_notes_sql, "EVERMORE private review-note column is not re-granted to album members")
require("grant select (" in private_notes_sql and "review_status" in private_notes_sql, "EVERMORE members retain only the approved review-state fields")
