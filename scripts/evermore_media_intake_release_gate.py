from pathlib import Path

page = Path("evermore.html").read_text().lower()
bucket_migration = Path("supabase/migrations/20261226000100_create_evermore_private_bucket.sql").read_text().lower()
registry_migration = Path("supabase/migrations/20261226190756_evermore_secure_media_registry_foundation.sql").read_text().lower()
audit = Path("docs/evermore-media-intake-readiness-audit.md").read_text().lower()

checks = {
    "intake page explicitly says uploads are not accepted": "not accepting uploads yet" in page,
    "file picker is described as local-only": "nothing is uploaded, transmitted, or saved" in page,
    "preview form explicitly says it is not a real submission": "not a legal consent record or a real submission" in page,
    "bucket migration creates a private bucket": "'evermore-private'" in bucket_migration and "false" in bucket_migration,
    "bucket migration does not create Storage access policies": "create policy" not in bucket_migration,
    "media registry is isolated in private schema": "private.evermore_media_assets" in registry_migration,
    "media registry has RLS and no client grants": "enable row level security" in registry_migration and registry_migration.count("from public, anon, authenticated") == 2,
    "media registry has no client policy or signed URL issuer": "create policy" not in registry_migration and "createSignedUploadUrl" not in registry_migration,
    "audit keeps intake explicitly disabled": "not ready — keep all real media intake disabled" in audit,
    "audit requires fail-closed malware scanning": "fail closed" in audit,
    "audit requires human release review and deletion verification": "human release review" in audit and "object deletion verification" in audit,
}

for label, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + label)
if not all(checks.values()):
    raise SystemExit(1)
