-- Family membership must not be granted by a caller-supplied user UUID.
-- The current family-membership schema has no verified invitation-acceptance
-- RPC. Keep read/leave behavior, but remove browser INSERT/UPDATE capability.
revoke insert, update on table public.family_members from authenticated;
