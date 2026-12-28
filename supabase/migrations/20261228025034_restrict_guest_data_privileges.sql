-- Authenticated guest-app clients need row-scoped CRUD only.
-- TRUNCATE bypasses row-level security; trigger creation and REFERENCES are not
-- required by the browser companion app and are therefore withheld.
revoke references, trigger, truncate on table public.guest_data from authenticated;
