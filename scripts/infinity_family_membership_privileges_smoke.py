from pathlib import Path

migration_dir = Path("supabase/migrations")
revoke = (migration_dir / "20261228030306_restrict_family_membership_mutations.sql").read_text(encoding="utf-8").lower()
policy = (migration_dir / "20261228030314_remove_uninvited_family_membership_policy.sql").read_text(encoding="utf-8").lower()

for statement in [
    "revoke insert, update on table public.family_members from authenticated",
]:
    if statement not in revoke:
        raise SystemExit(f"Missing family-membership privilege restriction: {statement}")

if 'drop policy if exists "owners can add family members" on public.family_members' not in policy:
    raise SystemExit("Missing removal of the unverified direct-add policy.")
if "revoke insert, update on table public.family_members from authenticated" not in policy:
    raise SystemExit("Missing defense-in-depth privilege revocation.")

for forbidden in ["revoke select", "revoke delete", "grant all"]:
    if forbidden in revoke or forbidden in policy:
        raise SystemExit(f"Unexpected family-membership privilege change: {forbidden}")

print("My Infinity family-membership least-privilege migration contract passed.")
