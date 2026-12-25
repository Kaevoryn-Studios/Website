# MY INFINITY Accounts — launch configuration

Project: **Infinity Accounts**  
Project reference: `pbapbzmkzfvjqcpdjhnq`  
Region: `us-east-1`  
Quoted project cost at creation: **$0/month**  
Website: https://kaevoryn-studios.github.io/Website/

## Already configured

- Separate Supabase project for MY INFINITY (not the TikNation database).
- Supabase Auth client integration on `infinity-auth.html`.
- Email/password sign-up and sign-in.
- Email verification flow (the hosted Supabase default).
- Password reset request and password update after the reset link.
- Profile editing.
- Per-user cloud save/restore for supported guest-plan records.
- Database tables for profiles, guest data, family groups, family memberships, and pending invitations.
- Row-level security on all user-facing tables.
- Private helper functions and restricted function execution grants.
- Supabase security advisor check returned no warnings after hardening.

## One-time dashboard configuration before public sign-up

Open the [Infinity Accounts URL Configuration](https://supabase.com/dashboard/project/pbapbzmkzfvjqcpdjhnq/auth/url-configuration).

1. Set **Site URL** to:
   `https://kaevoryn-studios.github.io/Website`
2. Add this exact **Redirect URL**:
   `https://kaevoryn-studios.github.io/Website/infinity-auth.html`
3. Save the settings.

This lets confirmation and password-reset emails return to the correct static website page. The site code uses that page as its redirect target.

## Email delivery limitation

Hosted Supabase projects require email confirmation by default. The built-in email sender is intended for development/testing and is restricted. For reliable public sign-up and password recovery at scale, configure a verified SMTP sender in the Supabase Auth SMTP settings. SMTP may have its own provider costs; do not enable a paid provider or upgrade without checking the price and getting approval first.

Until SMTP is configured, test delivery may be limited. Do not advertise unrestricted public email delivery as ready.

## Social sign-in

Google and Apple sign-in are not enabled. Each provider requires its own developer-console setup and credentials. Do not display those buttons as active until those credentials and redirect settings are configured.

## Family sharing

The database foundation for family groups, members, and pending invitations exists with row-level security. Invitation delivery and acceptance UI are not yet enabled. Do not claim that email invitations or shared family profiles work until that workflow is implemented and tested.

## Security and privacy

- The website contains only the Supabase publishable key. Never add a service-role key, database password, SMTP password, or provider secret to GitHub Pages.
- Passwords are handled by Supabase Auth; the website must never write raw passwords to local storage or application tables.
- Guest saves are private per authenticated user through row-level security.
- Cloud restore replaces matching local records only after explicit confirmation.
- Guest mode and local browser storage remain available without an account.
- This is not a ticketing, payment, reservation, or identity-verification system.
