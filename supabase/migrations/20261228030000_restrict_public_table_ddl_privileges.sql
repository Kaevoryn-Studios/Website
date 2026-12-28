-- Remove browser-role DDL privileges that can bypass RLS or alter table structure.
-- Preserve ordinary authenticated CRUD grants; RLS remains the row-level boundary.
DO $$
DECLARE t record;
BEGIN
  FOR t IN
    SELECT c.oid::regclass AS table_name
    FROM pg_class c
    JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE n.nspname = 'public' AND c.relkind IN ('r','p')
  LOOP
    EXECUTE format('REVOKE TRUNCATE, REFERENCES, TRIGGER ON TABLE %s FROM anon, authenticated', t.table_name);
  END LOOP;
END $$;

-- Supabase migrations normally create public tables as postgres. Keep future
-- postgres-owned tables from inheriting these unnecessary browser privileges.
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public
  REVOKE TRUNCATE, REFERENCES, TRIGGER ON TABLES FROM anon, authenticated;

-- New public functions must receive explicit grants before browser roles can call them.
ALTER DEFAULT PRIVILEGES FOR ROLE postgres IN SCHEMA public
  REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC, anon, authenticated;
