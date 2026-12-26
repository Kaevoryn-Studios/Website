from pathlib import Path

page = Path("evermore-permission-center.html").read_text()
timeless = Path("evermore-timeless.html").read_text()
ledger = Path("evermore-evidence-ledger.html").read_text()
home = Path("evermore.html").read_text()
scope_migration = Path("supabase/migrations/20261226185424_evermore_permission_scope_expansion.sql").read_text()
metadata_migration = Path("supabase/migrations/20261226185437_evermore_permission_center_metadata.sql").read_text()
base_migration = Path("supabase/migrations/20261226000300_create_evermore_permission_requests.sql").read_text()

checks = {
    "permission center page exists": "EVERMORE Permission" in page and "Permission Center" in page,
    "requires authenticated account": "signInWithPassword" in page and "auth.getSession" in page,
    "records all distinct purpose scopes": all(x in page for x in ["family_archive", "photo_likeness", "voice", "video", "ai_derivative", "family_sharing", "public_sharing"]),
    "creates one request per selected scope": "scopes.map(permission_type" in page and "evermore_permission_requests').insert(rows)" in page,
    "withdraws an individual submitted request": "status:'withdrawn'" in page and "withdrawn_at:new Date().toISOString()" in page,
    "does not let browser approve or review": "review_status" in page and "update({review_status" not in page,
    "discloses no reviewer queue or approval": "reviewer queue is not connected yet" in page and "Not reviewed" in page,
    "states request is not legal consent": "does not prove identity, rights, estate authority, or consent" in page,
    "does not accept files or capture media": 'type="file"' not in page.lower() and "getUserMedia" not in page and "mediaDevices" not in page,
    "scope migration includes archive and family sharing": "family_archive" in scope_migration and "family_sharing" in scope_migration,
    "metadata migration keeps review marker server-controlled": "review_status" in metadata_migration and "grant insert (subject_label, authority_reference)" in metadata_migration.lower(),
    "base table remains owner-scoped": "enable row level security" in base_migration.lower() and "owners can view their own evermore permission requests" in base_migration.lower(),
    "TIMELESS links permission center": 'href="evermore-permission-center.html"' in timeless,
    "Evidence Ledger links permission center": 'href="evermore-permission-center.html"' in ledger,
    "EVERMORE home links permission center": 'href="evermore-permission-center.html"' in home,
}
for label, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + label)
if not all(checks.values()):
    raise SystemExit(1)
