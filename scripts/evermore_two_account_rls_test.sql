-- Synthetic two-account RLS integration test.
-- Runs only against the disposable PostgreSQL service created by the CI workflow.
\set ON_ERROR_STOP on

-- Seed synthetic identities and records as the database owner.
INSERT INTO auth.users (id,email) VALUES
 ('00000000-0000-4000-8000-00000000000a','test-account-a@example.invalid'),
 ('00000000-0000-4000-8000-00000000000b','test-account-b@example.invalid');

INSERT INTO public.evermore_collections (id,owner_id,title)
VALUES ('10000000-0000-4000-8000-00000000000a','00000000-0000-4000-8000-00000000000a','TEST-A-PRIVATE');
INSERT INTO public.evermore_memories (id,owner_id,collection_id,title,story)
VALUES ('20000000-0000-4000-8000-00000000000a','00000000-0000-4000-8000-00000000000a',
        '10000000-0000-4000-8000-00000000000a','A-SECRET-CANARY-731','Synthetic private test data.');
INSERT INTO public.evermore_family_tree_people
 (id,owner_id,person_name,relationship,generation)
VALUES ('30000000-0000-4000-8000-00000000000a','00000000-0000-4000-8000-00000000000a',
        'A-TREE-CANARY','Synthetic test relation','My generation');

-- Account B must not read, update, delete, or create rows as Account A.
SET ROLE authenticated;
SET request.jwt.claim.sub = '00000000-0000-4000-8000-00000000000b';
DO $$
DECLARE n integer;
BEGIN
  SELECT count(*) INTO n FROM public.evermore_collections;
  IF n <> 0 THEN RAISE EXCEPTION 'FAIL: Account B read Account A collection'; END IF;
  SELECT count(*) INTO n FROM public.evermore_memories;
  IF n <> 0 THEN RAISE EXCEPTION 'FAIL: Account B read Account A memory'; END IF;
  SELECT count(*) INTO n FROM public.evermore_family_tree_people;
  IF n <> 0 THEN RAISE EXCEPTION 'FAIL: Account B read Account A family-tree record'; END IF;

  UPDATE public.evermore_memories SET story='tampered by B'
   WHERE id='20000000-0000-4000-8000-00000000000a';
  GET DIAGNOSTICS n = ROW_COUNT;
  IF n <> 0 THEN RAISE EXCEPTION 'FAIL: Account B updated Account A memory'; END IF;

  DELETE FROM public.evermore_family_tree_people
   WHERE id='30000000-0000-4000-8000-00000000000a';
  GET DIAGNOSTICS n = ROW_COUNT;
  IF n <> 0 THEN RAISE EXCEPTION 'FAIL: Account B deleted Account A family-tree record'; END IF;

  BEGIN
    INSERT INTO public.evermore_collections (owner_id,title)
    VALUES ('00000000-0000-4000-8000-00000000000a','B impersonates A');
    RAISE EXCEPTION 'FAIL: Account B inserted a collection owned by Account A';
  EXCEPTION WHEN insufficient_privilege THEN
    NULL; -- Expected row-level security rejection.
  END;

  BEGIN
    INSERT INTO public.evermore_family_tree_people
      (owner_id,person_name,relationship,generation)
    VALUES ('00000000-0000-4000-8000-00000000000a','B impersonates A','Synthetic','My generation');
    RAISE EXCEPTION 'FAIL: Account B inserted a tree record owned by Account A';
  EXCEPTION WHEN insufficient_privilege THEN
    NULL; -- Expected row-level security rejection.
  END;
END $$;
RESET ROLE;

-- Account A can still read its own synthetic records.
SET ROLE authenticated;
SET request.jwt.claim.sub = '00000000-0000-4000-8000-00000000000a';
DO $$
DECLARE n integer;
BEGIN
  SELECT count(*) INTO n FROM public.evermore_collections;
  IF n <> 1 THEN RAISE EXCEPTION 'FAIL: Account A cannot read its own collection'; END IF;
  SELECT count(*) INTO n FROM public.evermore_memories;
  IF n <> 1 THEN RAISE EXCEPTION 'FAIL: Account A cannot read its own memory'; END IF;
  SELECT count(*) INTO n FROM public.evermore_family_tree_people;
  IF n <> 1 THEN RAISE EXCEPTION 'FAIL: Account A cannot read its own family-tree record'; END IF;
END $$;
RESET ROLE;

-- Confirm the synthetic canaries remain unchanged after Account B's attempts.
DO $$
DECLARE v_story text; v_name text;
BEGIN
  SELECT story INTO v_story FROM public.evermore_memories
   WHERE id='20000000-0000-4000-8000-00000000000a';
  SELECT person_name INTO v_name FROM public.evermore_family_tree_people
   WHERE id='30000000-0000-4000-8000-00000000000a';
  IF v_story <> 'Synthetic private test data.' THEN
    RAISE EXCEPTION 'FAIL: Account A memory was modified';
  END IF;
  IF v_name <> 'A-TREE-CANARY' THEN
    RAISE EXCEPTION 'FAIL: Account A family-tree record was modified';
  END IF;
END $$;

\echo 'PASS: isolated two-account Memory Vault and Family Tree RLS checks.'
