-- Remove the owner INSERT policy as defense in depth. The family-creation
-- trigger still creates the owner's own membership row under its definer role.
drop policy if exists "Owners can add family members" on public.family_members;
revoke insert, update on table public.family_members from authenticated;
