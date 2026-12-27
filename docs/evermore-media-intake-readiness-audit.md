# EVERMORE media intake — production readiness audit

Audit date: 2026-12-27  
Status: **NOT READY — keep all real media intake disabled.**

This is a verified snapshot of the active Supabase project and repository. It is not a security certification or legal review.

## Verified production state

- The active project is healthy.
- The `evermore-private` Storage bucket exists, is private, has a 20 MiB per-object limit, and allows only the configured image/audio/video MIME declarations.
- No Storage object policies currently exist. This intentionally denies browser-side upload, read, listing, and deletion through Storage.
- The bucket currently contains zero objects.
- The private media registry and audit-event tables exist in the unexposed `private` schema. RLS is enabled and direct privileges for `PUBLIC`, `anon`, and `authenticated` are revoked.
- No EVERMORE media Edge Functions are deployed.
- The website's intake page is a local preview. File selection stays on the device; the preview form does not submit a real request or upload media.
- Supabase Security Advisor currently reports the two private media registry tables as RLS-enabled with no policies. That is intentional because they are server-only and have no client grants. It also reports leaked-password protection disabled.
- The Supabase organization currently reports the **Free** plan. Supabase's current password-security documentation says leaked-password protection is available on the Pro plan and above. Do not upgrade or incur a charge without explicit approval. Because this control is unavailable on the current plan, Gate A remains blocked; do not use production family accounts for media intake.
- No Auth configuration action was available through the connected tools, and no dashboard change was made. The setting must be enabled in an authorized admin session on an eligible plan and then independently verified.

## Release blockers

1. **Account security:** the current organization is on Supabase Free, while leaked-password protection is documented as Pro-and-above. Keep the project on its current plan unless the owner explicitly approves a paid upgrade. Before production account use, enable and verify this control on an eligible plan; also review MFA, session lifetime, recovery, rate limits, and abuse controls.
2. **Authority and permissions:** define purpose-specific, versioned permissions and an independently reviewed legal-authority process. A family relationship, submitted request, or limited reviewer decision is not proof of authority.
3. **Server-side intake:** deploy a verified-JWT Edge Function. Derive owner identity from the verified token; never accept owner IDs, bucket names, or object paths from the browser.
4. **Quarantine transfer:** generate random owner-prefixed object keys on the server, reserve a private registry row, enforce quota and rate limits, and issue only narrowly scoped, short-lived upload authorization. Keep quarantine inaccessible to family users.
5. **File validation:** verify magic bytes and parse safely; reject MIME mismatches, malformed files, archives, executables, unsupported codecs, and oversized content. Calculate SHA-256 server-side.
6. **Malware scanning:** integrate an isolated scanner with resource limits and timeouts. Scanner unavailable, error, or timeout must fail closed. No clean result means no release.
7. **Human release review:** require a separate human decision after clean scanning and authority review. Do not treat this as consent for voice, likeness, AI conversation, or sharing.
8. **Private retrieval:** implement owner-checked, purpose-checked retrieval. Never make the bucket public. Account for CDN and browser caching when designing revocation.
9. **Withdrawal and deletion:** implement access revocation, object deletion verification, retention expiry, backup expiry, legal holds, and immutable audit events. Test the complete deletion path.
10. **Operational readiness:** publish privacy notice and terms; add incident response, abuse reporting, monitoring, restore tests, and an independent security review.

## Implementation sequence

- **Gate A — account and authorization:** complete items 1–2 and verify them with test accounts.
- **Gate B — quarantined intake:** implement items 3–6 in a non-production test bucket/project first. No production family uploads.
- **Gate C — controlled release:** implement items 7–8 and prove cross-account isolation and revocation.
- **Gate D — lifecycle and launch:** implement items 9–10, run end-to-end security tests, and obtain independent review.

## Current user-facing promise

Keep the page explicit: the file picker is a local-only preview, no media is transmitted or stored, and real submissions are not being accepted. Do not remove this warning or add a live upload button until every release gate passes.
