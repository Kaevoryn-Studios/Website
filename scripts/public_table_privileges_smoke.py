from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
table_sql = (ROOT / "supabase/migrations/20261228025512_restrict_public_table_ddl_privileges.sql").read_text(encoding="utf-8").lower()
function_sql = (ROOT / "supabase/migrations/20261228025804_restrict_public_function_default_execute.sql").read_text(encoding="utf-8").lower()

required_table = [
    "revoke truncate, references, trigger on table",
    "from anon, authenticated",
    "alter default privileges for role postgres in schema public",
    "revoke truncate, references, trigger on tables from anon, authenticated",
]
for token in required_table:
    if token not in table_sql:
        raise SystemExit(f"Missing table least-privilege migration requirement: {token}")

required_function = [
    "alter default privileges for role postgres in schema public",
    "revoke execute on functions from public, anon, authenticated",
]
for token in required_function:
    if token not in function_sql:
        raise SystemExit(f"Missing function default-execute requirement: {token}")

for sql in (table_sql, function_sql):
    for forbidden in [
        "revoke select",
        "revoke insert",
        "revoke update",
        "revoke delete",
        "drop policy",
        "disable row level security",
        "grant all",
    ]:
        if forbidden in sql:
            raise SystemExit(f"Unexpected broad access change in migration: {forbidden}")

print("Public table and function privilege hardening checks passed.")
