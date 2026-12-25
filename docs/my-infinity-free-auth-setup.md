# MY INFINITY — No-Cost Account Setup (Firebase Spark)

Status: selected no-cost implementation path. **Not connected yet.** No project has been created, no billing plan has been changed, and no credentials have been entered.

## Decision

Use **Firebase Authentication on the Spark (no-cost) plan** for the first MY INFINITY account release. This avoids the Supabase active-project limit without pausing TikNation or Digital Technology Lab, and avoids a paid Supabase upgrade.

The first release should be deliberately narrow:
- Email + password account creation.
- Email verification.
- Email + password sign-in.
- Password-reset email.
- Sign-out and signed-in account status.
- Display name stored in Firebase Authentication profile.

Firebase documents these browser flows through its web SDK. Spark currently lists up to 1,000 address-verification emails/day and 150 password-reset emails/day. Limits and plan terms can change; confirm them in the Firebase console before public launch.

Official references:
- https://firebase.google.com/docs/auth/web/start
- https://firebase.google.com/docs/auth/web/password-auth
- https://firebase.google.com/docs/auth/web/manage-users
- https://firebase.google.com/docs/auth/faq-and-troubleshooting
- https://firebase.google.com/docs/auth/limits

## No-cost guardrails

- Keep the project on **Spark**. Do not switch to Blaze or add a billing account for this work.
- Do not enable paid phone/SMS verification, paid extensions, or paid add-ons.
- If Firebase asks for a billing upgrade to enable a feature, stop and leave that feature disconnected.
- Email/password verification and password reset are the initial supported flows; phone-number verification is out of scope.
- Monitor the usage and quota pages. If a quota is reached, pause that feature rather than enabling billing automatically.

## One-time Firebase console setup

1. Sign in to the Firebase console with the Google account that should own MY INFINITY's backend.
2. Create a project named **MY INFINITY** (or another name chosen by the owner).
3. Keep the project on the **Spark no-cost plan**. Do not attach a billing account.
4. Open **Authentication → Sign-in method** and enable **Email/Password** only.
5. Open **Authentication → Settings → Authorized domains** and add:
   - `kaevoryn-studios.github.io`
6. Register a **Web App** in Project settings.
7. Copy the web app's Firebase configuration object. The web config/API key is a public client identifier, not a server secret; never copy service-account JSON or private keys into the website.
8. Configure the email verification and password reset templates with clear MY INFINITY branding. Use the default Firebase-hosted action handler initially.
9. Confirm the project still reports the Spark plan.

## Website integration contract

The static GitHub Pages app can use Firebase's supported browser SDK for the initial identity flows. The website must not contain:
- Service-account JSON or private keys.
- Admin SDK credentials.
- Database service-role keys.
- Private signing secrets.

Only the Firebase web-app configuration belongs in the browser. Authentication must use Firebase's supported SDK methods, not direct hand-written REST calls.

Before enabling the client, add the exact web-app config to a dedicated configuration module. Do not commit a real config until the owner has created the Firebase project and supplied/approved the configuration. Keep the UI in its disconnected state until that happens.

Required behavior:
- Registration: create the user, set display name, send email verification, and clearly state that verification is required.
- Sign-in: authenticate and show the account state; do not treat an unverified email as a fully verified guest.
- Recovery: send a Firebase password-reset email and show a generic confirmation.
- Session: use Firebase Auth's documented state observer; show a sign-out control.
- Errors: map provider error codes to safe, understandable messages; do not reveal account existence unnecessarily.
- Never log passwords, ID tokens, reset links, or raw credentials.

## Family invitations are a separate phase

Do not implement family invitations by exposing an Admin SDK key or by sending email from browser code. The first no-cost milestone is individual account access only.

A later free-tier design can evaluate Firestore with strict Security Rules and shareable, expiring invitation links. Email delivery, role changes, guardian authority, invitation revocation, and abuse protection must be designed and tested before enabling family sharing. If a required service demands a paid plan, keep that feature off.

## Release checks

- Verify registration, verification email, verified sign-in, sign-out, password reset and invalid-password handling.
- Test the published GitHub Pages origin, not only localhost.
- Confirm the authorized domain is exact.
- Confirm no billing account or paid plan was enabled.
- Confirm no secrets are committed.
- Keep account UI labelled **not connected** until these checks pass.

## Current state

The existing `infinity-auth.html` is still a safe disconnected preview. Its API base is empty and its forms refuse to transmit credentials. This document records the no-cost provider decision; it does not claim that Firebase is configured or that account access is live.
