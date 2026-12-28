from pathlib import Path

migration = Path("supabase/migrations/20261228025034_restrict_guest_data_privileges.sql").read_text(encoding="utf-8").lower()
required = [
    "revoke references, trigger, truncate on table public.guest_data from authenticated",
]
for statement in required:
    if statement not in migration:
        raise SystemExit(f"Missing guest-data least-privilege rule: {statement}")
for forbidden in [
    "revoke select",
    "revoke insert",
    "revoke update",
    "revoke delete",
    "grant all",
]:
    if forbidden in migration:
        raise SystemExit(f"Unexpected guest-data privilege change: {forbidden}")
print("My Infinity guest-data least-privilege migration contract passed.")
