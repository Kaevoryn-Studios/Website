from pathlib import Path

migration = Path("supabase/migrations/20261226190756_evermore_secure_media_registry_foundation.sql").read_text().lower()
docs = Path("docs/evermore-secure-media-intake.md").read_text()
checks = {
    "server-only media registry is created in private schema": "private.evermore_media_assets" in migration,
    "append-only audit event registry is created": "private.evermore_media_asset_events" in migration,
    "both registry tables enable row-level security": migration.count("enable row level security") == 2,
    "browser and anonymous table privileges are revoked": migration.count("from public, anon, authenticated") == 2,
    "object path is owner-prefixed": "split_part(object_path, '/', 1) = owner_id::text" in migration,
    "media size is capped at 20 MiB": "byte_size <= 20971520" in migration,
    "malware scan and lifecycle states are explicit": "malware_scan_status" in migration and "quarantined" in migration and "deletion_pending" in migration,
    "docs keep intake disabled": "uploads are not enabled" in docs and "No upload form or upload endpoint" in docs,
    "docs require independent file signature checks and fail-closed scanning": "file signatures/magic bytes" in docs and "fail closed" in docs,
    "docs prohibit direct browser storage access": "Do not add owner-facing Storage policies" in docs,
    "docs require purpose-specific permission and human review": "purpose-specific permission request" in docs and "human authority review" in docs,
}
for label, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + label)
if not all(checks.values()):
    raise SystemExit(1)
