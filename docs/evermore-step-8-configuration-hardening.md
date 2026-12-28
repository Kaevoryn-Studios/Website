# EVERMORE Step 8 — Repository and Data API Configuration Hardening

## Scope
Read-only verification and a record of settings that require repository-owner or dashboard action. No production settings, database grants, Auth settings, Storage policies, or application code were changed in this step.

## GitHub repository: main branch
Checked on 2026-12-28:
- Repository: `Kaevoryn-Studios/Website`
- Default branch: `main`
- Branch API reports `protected: false` and `protection.enabled: false`.
- Repository rulesets endpoint returned an empty list.
- Required status checks are not enforced at the branch level.

### Recommended owner action
In GitHub, open **Settings → Rules → Rulesets → New branch ruleset** (or the equivalent branch protection page):
1. Target branch `main`.
2. Require a pull request before merging.
3. Require the two existing CI checks:
   - `HTML structure and local links`
   - `Responsive navigation and invitation interactions`
4. Block force pushes and branch deletion.
5. Save and verify the resulting ruleset.

This repository connection can read branch metadata but does not have permission to change repository administration settings. No attempt was made to bypass that permission boundary. Enabling rules should be done by an authorized repository owner.

## Supabase Data API schema exposure
Project: `Infinity Accounts` (`pbapbzmkzfvjqcpdjhnq`).

Read-only database checks on 2026-12-28:
- `current_setting('pgrst.db_schemas', true)` returned NULL.
- `current_setting('pgrst.db_extra_search_path', true)` returned NULL.
- No matching role/database override was found in `pg_db_role_setting`.
- `anon` does not have USAGE on schema `private`.
- `authenticated` and `service_role` do have USAGE on schema `private`.

**Important limitation:** these SQL results do not establish which schemas are configured as exposed in the Supabase Data API. The exposed-schema configuration must be checked in the Supabase Dashboard under **Project → Integrations → Data API → Exposed schemas**. Confirm that `private` is not listed. Do not change the list blindly; review any other application dependencies first.

## Security advisor
The current security check still reports:
- Leaked-password protection disabled (warning; this is an existing Auth setting).
- Informational no-policy findings for service-only private media tables and the RPC-only shared-album invitation table.

These no-policy findings are intentional under the current access model. Do not add broad browser policies merely to silence the linter. The leaked-password feature is plan-dependent; no upgrade is proposed under the $0/month constraint.

## Still pending
- Authorized owner applies and verifies GitHub branch rules.
- Dashboard confirms `private` is absent from Data API exposed schemas.
- Real two-account isolation test in a non-production environment with two separate test identities.
- Media uploads remain disabled until quarantine, scanning, review, authorization, retrieval, withdrawal, deletion, and audit controls are operational.

## Change record
Documentation only. No production database, Auth, Storage, Edge Function, GitHub settings, or user data changed.
