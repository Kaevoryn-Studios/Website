# My Infinity family-membership security boundary

Date: 2026-12-28  
Status: **Direct membership mutation disabled pending a verified invitation-acceptance flow.**

## What the live audit found

- `public.family_members` had RLS enabled and an owner-only INSERT policy.
- The policy checked that the caller owned the target family, but did not prove that the target `user_id` had accepted an invitation or agreed to join.
- Authenticated users had INSERT and UPDATE table grants.
- No deployed family-membership invitation-acceptance RPC or client workflow was found in the repository.
- The `on_infinity_family_created` trigger inserts the new family's owner's own membership row using the `add_infinity_family_owner()` SECURITY DEFINER trigger function.

An owner-only policy is not enough to establish the invited person's consent. Guessing or obtaining another account UUID could otherwise allow a family owner to add that account without its acceptance.

## Changes applied

- Revoked `INSERT` and `UPDATE` from `authenticated` on `public.family_members`.
- Dropped the `Owners can add family members` INSERT policy so a future accidental grant does not silently restore this path.
- Preserved authenticated `SELECT` for current family members.
- Preserved authenticated `DELETE` for the existing owner-or-self leave policy.
- Preserved service-role access and the family-creation trigger that adds the owner to their own new family.
- Did not alter `public.family_invitations`, EVERMORE shared-album invitations, shared-album membership RPCs, or production family rows.

## Verified live state

- Authenticated SELECT: allowed.
- Authenticated INSERT: denied.
- Authenticated UPDATE: denied.
- Authenticated DELETE: allowed under RLS.
- Anon SELECT/INSERT: denied.
- Service-role INSERT: retained.
- Family-owner auto-membership trigger: present.
- Direct family-membership INSERT policy: absent.

## Re-enable criteria

Do not restore direct browser INSERT. If family invitations are implemented later, use a narrow server-side acceptance operation that:
1. Requires a verified authenticated session.
2. Binds the invitation to a normalized email address or another verified recipient identity.
3. Checks pending status, expiry, revocation, and one-time use under a row lock.
4. Derives the joining user from `auth.uid()`, never a caller-supplied user UUID.
5. Adds only that authenticated user to the exact family and consumes the invitation atomically.
6. Writes an audit event and has two-account positive and negative tests.

This restriction does not disable the separate EVERMORE shared-album invitation flow, which has its own email-bound, one-time acceptance RPC and isolated two-account tests.
