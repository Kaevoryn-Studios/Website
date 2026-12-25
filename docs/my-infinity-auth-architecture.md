# MY INFINITY — Firebase Authentication Architecture

Status: browser integration adapter added; Firebase project configuration is still missing. **Authentication is not live.** No Firebase project has been created or connected by this repository change.

## Selected first release

Use Firebase Authentication on the Spark no-cost plan for individual guest accounts:
- Email/password registration.
- Display name on the Firebase Auth profile.
- Email verification before sign-in is accepted by the MY INFINITY UI.
- Email/password sign-in.
- Password-reset email.
- Signed-in state and sign-out.

Do not attach a billing account, upgrade to Blaze, or enable paid services as part of this work. If a required capability requests billing, stop and leave that capability disabled.

## Browser integration

Files:
- `infinity-auth.html`: guest-facing forms and account status.
- `infinity-firebase-auth.js`: modular Firebase browser SDK adapter.

The adapter uses Firebase JavaScript SDK 13.5.1 through the official Firebase CDN and imports only Firebase App and Authentication modules. The current configuration values are deliberate placeholders. While placeholders remain, the adapter reports `configured: false` and all forms refuse to send user input.

After the owner creates the Firebase project and registers the MY INFINITY web app, replace the four placeholder values in `infinity-firebase-auth.js` with the web configuration:
- `apiKey`
- `authDomain`
- `projectId`
- `appId`

Firebase web configuration is public client configuration, not a service-account secret. Never put service-account JSON, Admin SDK credentials, private signing keys or privileged database keys in this file or any browser bundle.

## Console setup

1. Create a separate Firebase project for MY INFINITY.
2. Keep it on Spark; do not add a billing account.
3. Enable only Email/Password in Authentication → Sign-in method.
4. Add `kaevoryn-studios.github.io` to Authentication → Settings → Authorized domains.
5. Register a Web App and copy its Firebase config into the adapter placeholders.
6. Configure verification and password-reset email templates.
7. Test the published origin before inviting users.

## Client behavior and security

- Firebase Auth SDK owns authentication state and its token persistence; application code does not manually store passwords or copy ID tokens into localStorage.
- Registration creates the Firebase user, sets the display name, and sends a verification email.
- The UI refuses normal sign-in until `emailVerified` is true. An unverified sign-in attempt triggers another verification email and signs out.
- Recovery uses Firebase's password-reset email flow and a generic public confirmation.
- Provider error codes are mapped to safe user-facing messages.
- The web API key is not an authorization boundary. Configure Firebase API-key restrictions where applicable, protect any future Firestore/Storage resources with strict Security Rules, and verify Firebase ID tokens server-side for privileged operations.
- Never trust a browser-supplied user ID or profile role to authorize family, ticket, payment, or staff operations.

## Family invitations: later phase

Family invitations remain disabled. Do not create invitations by exposing an Admin SDK key or by sending email from browser code. A later phase needs a trusted backend or carefully constrained server-side workflow, invitation expiry/revocation, explicit acceptance, role enforcement, guardian controls, auditability and privacy review. Do not turn on a paid service to achieve this without a separate decision.

## Release checks

Before calling individual account access live:
- Confirm the project is on Spark and no billing account was attached.
- Confirm Email/Password is enabled and the GitHub Pages domain is authorized.
- Test registration, verification email, verified sign-in, unverified sign-in, sign-out, password reset and error handling on the published site.
- Confirm no service-account key or private credential appears in the repository.
- Review email template links and account deletion/support policy.
- Keep the UI in setup mode until all checks pass.

## Official references

- Firebase web setup: https://firebase.google.com/docs/web/setup
- Firebase browser CDN setup: https://firebase.google.com/docs/web/alt-setup
- Firebase Authentication web setup: https://firebase.google.com/docs/auth/web/start
- Email/password authentication: https://firebase.google.com/docs/auth/web/password-auth
- Manage users and verification: https://firebase.google.com/docs/auth/web/manage-users

## Current state

The integration code is prepared but configuration placeholders remain. No account can yet be registered or authenticated. No Firebase project, email template, provider setting, database, or production service has been connected by this change.
