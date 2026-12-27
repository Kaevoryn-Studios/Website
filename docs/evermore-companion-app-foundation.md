# EVERMORE companion app — foundation and release plan

Date: 2026-12-27  
Status: **Installable public preview shell; connected family app not yet released.**

## Delivered in this milestone

- The companion preview now includes a web app manifest and an install action where the browser supports installation.
- A service worker caches only the public companion preview page and shared stylesheet so the shell can reopen offline.
- The worker does not cache API responses, authenticated pages, family records, private media, credentials, or user-generated content.
- Existing navigation remains a preview of the Family, Stories, Home, and Care areas.
- No login form pretends to authenticate. No private upload, cloud sync, push notification, or offline family-record feature is enabled.

## Why connected accounts are not switched on yet

The active Supabase organization was verified on the Free plan. The current media-intake audit records leaked-password protection as unavailable on that plan, and the security control remains disabled. No account-hardening change has been made. Do not upgrade or incur a charge without the owner's explicit approval.

The secure-media bucket remains private, with no browser Storage object policies and no media Edge Functions. Keep real media intake disabled. The installable shell is not a substitute for account security or backend authorization.

## Connected-app implementation sequence

### Gate A — account security and family authority

- Resolve the leaked-password protection plan blocker only with explicit approval for any paid plan change; otherwise choose and verify an alternative account-security design before production sign-in.
- Review MFA, email verification, recovery, session lifetime, rate limits, abuse throttling, and account deletion.
- Define family membership invitations, roles, revocation, and account recovery.
- Establish purpose-specific consent and a separately reviewed lawful-authority process. A family relationship or invitation is not proof of authority.
- Test two independent accounts and verify that each can access only its own authorized family space.

### Gate B — private text records

- Design the minimum data model for family spaces, memberships, story records, and audit events.
- Enable RLS on every exposed table and grant only the required operations.
- Enforce membership and role checks in database policies; never trust client-supplied owner IDs or editable user metadata.
- Add automated cross-account and revoked-member tests before connecting the UI.
- Keep private records out of service-worker caches and browser analytics.

### Gate C — secure media

- Keep the existing private bucket private and browser Storage policies absent.
- Select and approve a real malware scanner and data-processing terms.
- Implement server-verified reservations, quarantine, signature validation, scanning, independent human review, and narrowly scoped retrieval.
- Fail closed on scanner errors, timeouts, unknown results, stale permissions, and audit failures.
- Do not add upload UI until the complete end-to-end security test suite passes.

### Gate D — release and operations

- Implement withdrawal, retention, verified deletion, backup expiry, incident response, monitoring, and restore tests.
- Publish privacy notices and terms and obtain independent security review.
- Verify installation, update behavior, account isolation, permission revocation, and deletion on supported devices.
- Obtain explicit approval for each release gate.

## Acceptance checks for this preview

- [ ] The browser offers installation on supported browsers.
- [ ] The installed shell opens the public preview offline after its first successful load.
- [ ] Only the public preview HTML and shared stylesheet are cached.
- [ ] No authenticated data, personal records, media, or API response is cached.
- [ ] Connected account, cloud sync, uploads, and AI likeness features remain clearly unavailable until their release gates pass.

A successful static-site deployment proves that the website built and deployed. It is not a security certification and does not mean the connected family app is production-ready.


## Step 1 — Family Account Center (implementation milestone)

- Added `evermore-account-center.html` as the central account entry point for account creation, email/password sign-in, password-reset requests, profile display-name updates, password changes, and sign-out.
- The account page uses the existing Supabase Auth project and publishable browser key only. It does not expose a service-role key or treat editable user metadata as authorization.
- Email confirmation status is displayed from the authenticated user's provider-confirmed email timestamp. Confirmation proves control of that inbox only; it does not establish legal identity, family relationship, estate authority, or consent.
- The page links to the existing protected Shared Family Albums workflow, which already supports one-time, email-bound invitation codes, viewer/contributor roles, expiry, revocation, and owner review of written submissions.
- Added entry points from Family Home and the installable companion preview.

### Remaining production gates for Step 1

- Verify the hosted Auth email-confirmation, redirect allowlist, recovery, SMTP, password-strength, and rate-limit settings in the Supabase project before inviting public users. The static-site repository cannot verify or change all hosted Auth settings.
- Supabase leaked-password protection is unavailable on the project's current Free plan. Do not claim this account center is production-hardened or upgrade without the owner's explicit approval.
- MFA enrollment and mandatory MFA enforcement are not enabled across all protected EVERMORE pages. Do not imply that optional MFA alone protects every route.
- Run independent cross-account, email-confirmation, recovery, invitation expiry/revocation, and access-removal tests before production release.
- Family invitations and email confirmation are account/access controls, not legal identity or authority verification. Sensitive media and likeness processing remain disabled.


## Step 2 — Private Media Security (verified foundation milestone)

A live read-only audit of the connected Supabase project was performed on 2026-12-27 and recorded in \`docs/evermore-private-media-security-audit.md\`.

- The \`evermore-private\` bucket is private, limited to 20 MiB per object, and configured with an explicit media MIME allowlist.
- The bucket contains zero objects.
- There are no policies on \`storage.objects\`; browser upload, listing, and download remain denied by default.
- Both private media registry tables have RLS enabled and no direct table privileges for \`anon\` or \`authenticated\`.
- No Supabase Edge Functions are deployed, so there is no upload endpoint, quarantine workflow, malware scanner, or signed retrieval service.
- Supabase Security Advisor still reports leaked-password protection disabled. Do not claim the account layer is production-hardened or upgrade the plan without explicit approval.
- A read-only preflight query is committed at \`docs/sql/evermore-private-media-preflight.sql\`.

This is a verified fail-closed baseline, not a complete secure-media pipeline. Do not add upload controls or open Storage policies until server-side family authorization, one-time upload reservations, private quarantine, file-signature validation, malware scanning, human review, short-lived authorized retrieval, retention/deletion, incident response, and independent cross-account tests are implemented.

A further hardening item is to remove unnecessary \`USAGE\` on the \`private\` schema from \`authenticated\` through a reviewed, version-controlled migration. No schema mutation was made during this audit. Do not leave untracked SQL drift.
