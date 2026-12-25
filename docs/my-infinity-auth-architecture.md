# MY INFINITY — Authentication & Family Service Architecture

Status: frontend integration client and API contract drafted. **No identity provider, database, email sender, or production auth API is connected.** Do not deploy as a live sign-in service until the requirements below are implemented and independently reviewed.

## Hosting boundary

The current public prototype is a static GitHub Pages site. GitHub Pages cannot execute the required server-side authentication endpoints. The browser must never validate passwords, mint sessions, store password hashes, or treat localStorage as an account database.

Recommended deployment shape:
- Keep the public guest UI static or move the app behind a supported edge host.
- Deploy a separate HTTPS authentication API on a managed server/edge platform.
- Use a managed OIDC identity provider or a mature authentication service rather than custom cryptography.
- Use a server-side database for guest profiles, family relationships, invitation state, consent and audit events.
- Configure exact production origins, secrets, email delivery and domain ownership before enabling forms.

## Browser integration

Page: `infinity-auth.html`

The integration client has a deliberately empty `API_BASE`. Set it only to a production HTTPS API after deployment, CORS/CSRF review and end-to-end testing. If it is empty, every form refuses to transmit data. No credentials or sessions are written to localStorage, sessionStorage or IndexedDB.

The client expects JSON over HTTPS and browser-managed secure cookies. The API must allow credentials only from the exact approved MY INFINITY origin; never use wildcard CORS with credentials.

## API contract

All endpoints are HTTPS and JSON. Use generic public errors where account existence could otherwise be disclosed.

| Method | Path | Purpose |
|---|---|---|
| POST | `/v1/auth/register` | Create pending guest account; verify email before activation |
| POST | `/v1/auth/login` | Authenticate and issue server session cookie |
| GET | `/v1/auth/session` | Return minimal current account profile or 401 |
| POST | `/v1/auth/logout` | Revoke current session and clear cookie |
| POST | `/v1/auth/password/forgot` | Send generic recovery response and one-time link |
| POST | `/v1/auth/password/reset` | Consume one-time token and update password |
| POST | `/v1/family/invitations` | Create expiring invitation for an authorized organizer |
| POST | `/v1/family/invitations/accept` | Accept invitation after authentication and consent |
| GET | `/v1/family` | Return only family members visible to current account |
| DELETE | `/v1/family/members/{memberId}` | Revoke access/remove a member under policy |

### Request examples

Registration:
```json
{"displayName":"Dreamer","email":"guest@example.com","password":"user-entered-secret","termsAccepted":true}
```

Login:
```json
{"email":"guest@example.com","password":"user-entered-secret"}
```

Invitation:
```json
{"email":"family@example.com","role":"adult"}
```

The browser should receive only a minimal account projection (opaque internal ID, display name, verified state, role summary). Never return password hashes, reset tokens, invitation secrets, provider tokens or private audit details.

## Required security controls

- Prefer managed OIDC / passkeys and MFA. If passwords are supported, hash server-side with Argon2id using reviewed parameters and unique salts.
- Set session cookies Secure, HttpOnly and SameSite=Lax or Strict as compatible with the chosen deployment; rotate session IDs after authentication and privilege changes.
- Keep access/session tokens out of browser storage. Revoke sessions on logout, password reset, suspicious activity and account disablement.
- Validate Origin/Host and CSRF protections for cookie-authenticated mutations. Use exact CORS allowlists.
- Rate-limit login, registration, recovery, verification and invitation endpoints; add abuse detection and safe lockout/backoff.
- Use generic login/recovery responses to limit account enumeration. Never log passwords, raw tokens or sensitive request bodies.
- Email verification and password reset tokens must be random, single-use, short-lived, stored only as hashes and invalidated after use.
- Use invitation tokens that are random, single-use, expiring, revocable and bound to the intended email and role.
- Require explicit invitation acceptance; enforce organizer authority and least privilege on every API call.
- Child profiles require verified parent/guardian authority, age-appropriate design and a privacy/legal review before launch.
- Add audit events for sign-in, recovery, invitation, role changes, session revocation and account deletion without storing secrets.
- Provide account export/deletion and retention policies; encrypt sensitive data at rest and in transit.
- Add security testing, dependency scanning, monitoring, backup/restore and incident response before launch.

## Family permission model

- Owner/organizer: manages their family group and issues/revokes invitations.
- Adult member: accepts their own invitation and sees only explicitly shared trip information.
- Child profile: managed by a verified parent/guardian; no independent invitation or public discoverability.
- Limited guest: temporary, revocable access to selected visit details only.

Never infer parent/guardian authority from a display name or a locally stored roster.

## Data migration plan

Existing browser data is not an authenticated identity:
- `kaevorynInfinityGuestProfile.v1`: optional display name only.
- `kaevorynInfinityParty.v1`: local trip-planning roster, not verified identities or consent.
- Itinerary, passport, vacation and other drafts remain local until a separate, explicit import/migration flow is designed.

Do not silently upload local data after sign-in. Show the user a preview, obtain explicit consent, validate fields server-side, and preserve a rollback path.

## Launch gate

Before calling account access live: select and configure the provider; establish the API host and database; configure verified email delivery and DNS; complete privacy/terms and child-safety review; test registration, email verification, login, logout, recovery, session revocation, invitation acceptance, access control and account deletion; perform independent security review. Until then, the UI must continue to say **IDENTITY PROVIDER NOT CONNECTED**.
