# EVERMORE Step 6 — Security follow-up audit

**Status:** Investigation documented; no production settings or database objects changed.  
**Environment:** Existing Supabase project, read-only inspection only.  
**Cost constraint:** Keep the project on its existing $0/month setup. Do not enable paid features or create paid infrastructure.

## 1. Shared-album helper functions

The live database inspection found these functions in the `private` schema:

- `private.evermore_is_shared_album_member(uuid, uuid)`
- `private.evermore_is_shared_album_owner(uuid, uuid)`
- `private.evermore_can_write_shared_album(uuid, uuid)`

All three are `SECURITY DEFINER`, use a fixed `search_path` of `pg_catalog, public`, are executable by `authenticated`, and are not executable by `anon`. Their current definitions answer membership/ownership questions using the supplied user ID.

The current shared-album RLS policies call these helpers with `(select auth.uid())`, not a caller-controlled user ID. This is important: the policy expressions themselves bind the helper check to the signed-in identity.

The authenticated role has `USAGE` on the `private` schema. The SQL setting `pgrst.db_schemas` was not readable from the database session (it returned NULL), so this audit could not establish whether `private` is included in the Data API's exposed-schema list. **Do not treat that NULL as proof either way.**

### Required dashboard verification before any database change

1. Open Supabase Dashboard → Project → Integrations → Data API → Exposed schemas.
2. Confirm that `private` is **not** listed. Keep the exposed list limited to schemas intentionally used by the application (normally `public` and `graphql_public`).
3. If `private` is already absent, leave the helper functions and grants unchanged. The functions remain available to RLS policy evaluation, while the schema is not directly addressable through the Data API.
4. If `private` is listed, remove it from the exposed-schema list and save/reload the API configuration. Do not revoke `authenticated` execute or schema usage as a quick fix: the current RLS policies depend on those helpers and could stop working.
5. After confirming the schema is not exposed, test the Data API endpoint for one helper in a controlled, authenticated browser session. The expected response is a schema-not-exposed error (PostgREST `PGRST106`), not a successful RPC response. Do not include real user or album identifiers in screenshots or logs.

If the dashboard cannot confirm the setting, leave this item marked **unverified** and do not change grants or function definitions. A future design change may replace parameterized helper functions with caller-bound helpers, but that requires a complete policy review and regression tests first.

## 2. Leaked-password protection warning

The live Supabase Security Advisor reports `auth_leaked_password_protection` as a warning.

Supabase's current password-security documentation says HaveIBeenPwned-backed leaked-password protection is available on the **Pro plan and above**. It is not included in the Free plan. Enabling it would therefore violate this project's $0/month constraint.

**Decision:** Leave the setting unchanged. Do not upgrade the project or add a paid password-scanning service.

Free-plan safeguards to retain:
- Require a strong minimum password length in the existing Auth configuration where available.
- Encourage unique passwords and password-manager use in user-facing security guidance.
- Keep basic MFA available as an optional additional account safeguard.
- Keep account recovery and session flows tested; do not make an Auth setting change without checking its effect on existing sign-in flows.

The warning is a known plan limitation, not evidence that a user's password has been compromised.

## 3. Informational RLS advisor findings

The Security Advisor reports RLS-enabled/no-policy notices for:
- `private.evermore_media_asset_events`
- `private.evermore_media_assets`
- `private.evermore_media_authorizations`
- `private.evermore_media_upload_reservations`
- `public.evermore_shared_album_invitations`

These are intentional service-only or RPC-only boundaries. Do not add broad policies to silence the linter. Preserve the existing restricted grants and server-only media reservation boundary.

## 4. Verification record

Read-only checks confirmed:
- The three helper functions are not executable by `anon`.
- They are executable by `authenticated`, as required by current RLS policy expressions.
- The relevant RLS policies pass `auth.uid()` as the user argument.
- The private media tables remain without direct browser policies.
- The invitation table remains without direct browser policies.
- No production rows, users, policies, grants, functions, Auth settings, or Storage settings were changed during this audit.

Still pending:
- Human confirmation that `private` is absent from the Data API exposed-schema list.
- A controlled API-level negative test for direct helper RPC access.
- Real two-account privacy testing, which still requires an isolated non-production environment and two separate test identities.

## References

- [Supabase: Securing your API](https://supabase.com/docs/guides/api/securing-your-api)
- [Supabase: Password security](https://supabase.com/docs/guides/auth/password-security)
- [Supabase: Pricing and plan features](https://supabase.com/pricing)
