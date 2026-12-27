from pathlib import Path
import re

page = Path("evermore.html").read_text(encoding="utf-8").lower()
audit = Path("docs/evermore-media-intake-readiness-audit.md").read_text(encoding="utf-8").lower()
blueprint = Path("docs/evermore-secure-media-blueprint.md").read_text(encoding="utf-8").lower()

migration_files = sorted(Path("supabase/migrations").glob("*.sql"))
storage_policy_pattern = re.compile(
    r"create\s+policy\b[\s\S]{0,500}?\bon\s+(?:storage\s*\.\s*)?objects\b",
    re.IGNORECASE,
)
storage_policy_migrations = [
    str(path) for path in migration_files
    if storage_policy_pattern.search(path.read_text(encoding="utf-8"))
]

function_files = sorted(Path("supabase/functions").rglob("*.ts")) if Path("supabase/functions").exists() else []
media_function_markers = ("evermore-private", "evermore_media_assets", "evermore-media-intake")
media_function_files = [
    str(path) for path in function_files
    if any(marker in path.read_text(encoding="utf-8").lower() for marker in media_function_markers)
]

checks = {
    "intake page still says real uploads are not accepted": "not accepting uploads yet" in page,
    "intake page still says no media is transmitted or saved": "nothing is uploaded, transmitted, or saved" in page,
    "production audit still explicitly blocks intake": "not ready — keep all real media intake disabled" in audit,
    "blueprint explicitly requires fail-closed scanner behavior": "fail closed" in blueprint,
    "blueprint requires independent human release review": "human release review" in blueprint,
    "no migration creates a Storage object policy": not storage_policy_migrations,
    "no EVERMORE media Edge Function source is present": not media_function_files,
}

for label, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + label)

if storage_policy_migrations:
    print("Storage policy migrations found: " + ", ".join(storage_policy_migrations))
if media_function_files:
    print("Media Edge Function source found: " + ", ".join(media_function_files))

if not all(checks.values()):
    raise SystemExit(1)
