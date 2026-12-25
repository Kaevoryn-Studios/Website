# MY INFINITY — Local-First Guest Architecture

Status: **Guest mode is the default. No authentication provider is connected or required.**

MY INFINITY is a static, browser-based guest companion. Its existing planning tools save their own drafts in browser storage. The guest can open the app and use those tools without creating an account.

## Local data

Existing features use separate versioned keys, including:
- `kaevorynInfinityGuestProfile.v1`
- `kaevorynInfinityJourney`
- `kaevorynInfinityPassport.v1`
- `kaevorynInfinityParty.v1`
- `kaevorynInfinityVacationDraft.v1`
- `kaevorynInfinityLiveFavorites.v1`

Each feature should continue to own only the records it is designed to update. Read-only dashboards must not overwrite source records. Do not combine or migrate keys without a deliberate, tested migration.

## Limitations to disclose

- Browser-local data is generally available only in the same browser profile and device.
- Clearing site data, private browsing, browser storage eviction or device loss may remove drafts.
- Local data is not a backup, secure vault, cloud account or shared family profile.
- No live tickets, payments, reservations, park operations, messaging, invitations, location tracking or staff dispatch are connected by this architecture.

## Next reliability milestone

Build a user-controlled export and restore feature for the supported MY INFINITY local records. Validate file structure and version, preview what will be restored, preserve unrelated browser data, and never silently overwrite existing records. Provide clear warnings about the contents of an exported file and encourage guests to store it somewhere private.

## Optional future cloud sync

Do not build or require a new MY INFINITY account now. If guests later request cross-device sync, evaluate opt-in sign-in through an identity provider they already use (such as Google or Apple) and a separately secured data service. This is a future decision, not a current integration. Local guest mode must remain available when sync is declined or unavailable.

## Cancelled provider setup

The Firebase setup path is cancelled for this milestone. No Firebase project/configuration is required. No billing should be attached, and no existing Supabase project should be paused, deleted or upgraded for MY INFINITY.
