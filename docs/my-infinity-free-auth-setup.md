# MY INFINITY — Account-Free Guest Mode

Status: **Guest mode is the default. No account provider is configured or required.**

## Product decision

MY INFINITY should open directly for guests. Do not require registration, email, password, Firebase, Supabase, a billing account or a new third-party account to use the park companion.

## What works without an account

- Guest display name and profile preferences.
- Journey Planner and saved itinerary.
- Passport progress and collectibles.
- Family & Friends planning roster.
- Vacation planning draft.
- Saved entertainment and dining interests.
- Comfort preferences, notes and guest-help reminders.
- Park maps, navigation and discovery tools.

These features use browser-local storage and remain on the same browser/device. They are not cloud-backed or shared automatically.

## Privacy and data safety

- Collect no sign-in credentials in guest mode.
- Do not send local planning data to an identity provider.
- Tell guests that clearing browser data or changing devices may remove access to local drafts.
- Build an explicit export/backup and restore feature before guests rely on local data for important plans.
- Never imply that a local family roster is a shared family account or that a local lost-item note reaches staff.

## Optional future sync

Only if there is a real product need and guests want it, evaluate opt-in cloud sync using an existing identity provider (for example, a Google or Apple account) rather than requiring a newly created MY INFINITY-specific account. No provider is selected or connected now. Keep the local guest experience fully usable if sync is unavailable or declined.

## Security boundary

Local browser storage is not a secure account vault. Do not store passwords, payment details, ticket credentials, identity documents or sensitive personal information there. Real ticket validation, reservations, staff tools, invitations and shared family permissions require separately reviewed trusted services.

## Superseded setup

The prior Firebase Spark setup path is cancelled. No Firebase project should be created for this milestone, no billing should be attached, and no existing Supabase projects should be paused, deleted or upgraded.
