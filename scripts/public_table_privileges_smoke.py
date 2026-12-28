from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
migration = ROOT / "supabase/migrations/20261228030000_restrict_public_table_ddl_privileges.sql"
sql = migration.read_text(encoding="utf-8").lower()

required = [
    "revoke truncate, references, trigger on table",
    "from anon, authenticated",
    "alter default privileges for role postgres in schema public",
    "revoke truncate, references, trigger on tables from anon, authenticated",
    "alter default privileges for role postgres in schema public",
    "revoke execute on functions from public, anon, authenticated",
]
for token in required:
    if token not in sql:
        raise SystemExit(f"Missing least-privilege migration requirement: {token}")

for forbidden in [
    "revoke select",
    "revoke insert",
    "revoke update",
    "revoke delete",
    "drop policy",
    "disable row level security",
    "grant all",
    "revoke execute on functions from service_role",
]:
    if forbidden in sql:
        raise SystemExit(f"Unexpected broad access change in migration: {forbidden}")

print("Public table DDL privilege hardening checks passed.")
