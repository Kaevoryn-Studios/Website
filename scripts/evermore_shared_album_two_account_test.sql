-- Shared-album authorization integration test.
-- Runs only in the disposable PostgreSQL service from evermore-isolated-rls-test.yml.
\set ON_ERROR_STOP on

INSERT INTO auth.users (id,email,email_confirmed_at) VALUES
 ('00000000-0000-4000-8000-00000000000d','album-owner@example.invalid',now()),
 ('00000000-0000-4000-8000-00000000000e','album-member@example.invalid',now()),
 ('00000000-0000-4000-8000-00000000000f','album-outsider@example.invalid',now()),
 ('00000000-0000-4000-8000-000000000010','unverified@example.invalid',NULL);

SET ROLE authenticated;
CREATE TEMP TABLE test_invitation_tokens(name text primary key, token uuid not null);
CREATE TEMP TABLE test_ids(name text primary key, id uuid not null);
RESET ROLE;

-- Browser roles must never receive direct access to invitation rows or bearer tokens.
DO $block$
BEGIN
  IF has_table_privilege('anon','public.evermore_shared_album_invitations','SELECT')
     OR has_table_privilege('authenticated','public.evermore_shared_album_invitations','SELECT')
     OR has_table_privilege('authenticated','public.evermore_shared_album_invitations','INSERT')
     OR has_table_privilege('authenticated','public.evermore_shared_album_invitations','UPDATE')
     OR has_table_privilege('authenticated','public.evermore_shared_album_invitations','DELETE') THEN
    RAISE EXCEPTION 'FAIL: browser role has direct invitation-table access';
  END IF;
END $block$;

-- Account A creates the album and invites Account B as a viewer.
SET ROLE authenticated;
SET request.jwt.claim.sub = '00000000-0000-4000-8000-00000000000d';
INSERT INTO public.evermore_shared_albums(id,owner_id,title,description)
VALUES ('10000000-0000-4000-8000-000000000001',
        '00000000-0000-4000-8000-00000000000d',
        'Synthetic family album','Isolated authorization test');
INSERT INTO test_invitation_tokens
SELECT 'member',public.evermore_create_album_invitation(
  '10000000-0000-4000-8000-000000000001','album-member@example.invalid','viewer');
RESET ROLE;

-- Account C is not a member and cannot see the album or its contents.
SET ROLE authenticated;
SET request.jwt.claim.sub = '00000000-0000-4000-8000-00000000000f';
DO $block$
DECLARE n integer; denied boolean := false;
BEGIN
  SELECT count(*) INTO n FROM public.evermore_shared_albums;
  IF n <> 0 THEN RAISE EXCEPTION 'FAIL: outsider read a private shared album'; END IF;
  SELECT count(*) INTO n FROM public.evermore_shared_album_entries;
  IF n <> 0 THEN RAISE EXCEPTION 'FAIL: outsider read shared-album entries'; END IF;
  BEGIN
    PERFORM public.evermore_create_album_invitation(
      '10000000-0000-4000-8000-000000000001','intruder@example.invalid','viewer');
  EXCEPTION WHEN OTHERS THEN denied := true;
  END;
  IF NOT denied THEN RAISE EXCEPTION 'FAIL: outsider created an invitation'; END IF;
END $block$;
RESET ROLE;

-- Account B accepts the email-bound invitation. Reuse must fail.
SET ROLE authenticated;
SET request.jwt.claim.sub = '00000000-0000-4000-8000-00000000000e';
SELECT public.evermore_accept_album_invitation(token)
FROM test_invitation_tokens WHERE name='member';
DO $block$
DECLARE denied boolean := false; v_token uuid;
BEGIN
  SELECT token INTO v_token FROM test_invitation_tokens WHERE name='member';
  BEGIN
    PERFORM public.evermore_accept_album_invitation(v_token);
  EXCEPTION WHEN OTHERS THEN denied := true;
  END;
  IF NOT denied THEN RAISE EXCEPTION 'FAIL: accepted invitation was reusable'; END IF;
END $block$;
-- A viewer can read the album and membership, but cannot submit entries.
DO $block$
DECLARE n integer; denied boolean := false;
BEGIN
  SELECT count(*) INTO n FROM public.evermore_shared_albums;
  IF n <> 1 THEN RAISE EXCEPTION 'FAIL: invited viewer cannot read album'; END IF;
  SELECT count(*) INTO n FROM public.evermore_shared_album_members;
  IF n <> 1 THEN RAISE EXCEPTION 'FAIL: invited viewer cannot read membership'; END IF;
  BEGIN
    INSERT INTO public.evermore_shared_album_entries(album_id,author_id,title,story)
    VALUES ('10000000-0000-4000-8000-000000000001',
            '00000000-0000-4000-8000-00000000000e','Viewer attempt','Must be rejected');
  EXCEPTION WHEN OTHERS THEN denied := true;
  END;
  IF NOT denied THEN RAISE EXCEPTION 'FAIL: viewer inserted an entry'; END IF;
END $block$;
RESET ROLE;

-- Account A can list invitations/members and promote B to contributor.
SET ROLE authenticated;
SET request.jwt.claim.sub = '00000000-0000-4000-8000-00000000000d';
DO $block$
DECLARE n integer;
BEGIN
  SELECT count(*) INTO n FROM public.evermore_list_album_invitations('10000000-0000-4000-8000-000000000001');
  IF n <> 1 THEN RAISE EXCEPTION 'FAIL: owner cannot list its invitation'; END IF;
  SELECT count(*) INTO n FROM public.evermore_list_shared_album_members('10000000-0000-4000-8000-000000000001');
  IF n <> 1 THEN RAISE EXCEPTION 'FAIL: owner cannot list its member'; END IF;
END $block$;
SELECT public.evermore_set_shared_album_member_role(
  '10000000-0000-4000-8000-000000000001',
  '00000000-0000-4000-8000-00000000000e','contributor');
RESET ROLE;

-- Account B as contributor may submit a pending entry, but cannot self-approve it.
SET ROLE authenticated;
SET request.jwt.claim.sub = '00000000-0000-4000-8000-00000000000e';
WITH new_entry AS (
  INSERT INTO public.evermore_shared_album_entries(album_id,author_id,title,story)
  VALUES ('10000000-0000-4000-8000-000000000001',
          '00000000-0000-4000-8000-00000000000e',
          'Contributor submission','Pending until owner review')
  RETURNING id
)
INSERT INTO test_ids SELECT 'entry',id FROM new_entry;
DO $block$
DECLARE n integer; denied boolean := false; v_entry_id uuid;
BEGIN
  SELECT id INTO v_entry_id FROM test_ids WHERE name='entry';
  SELECT count(*) INTO n FROM public.evermore_shared_album_entries
    WHERE id=v_entry_id AND review_status='pending';
  IF n <> 1 THEN RAISE EXCEPTION 'FAIL: contributor cannot see own pending entry'; END IF;
  BEGIN
    UPDATE public.evermore_shared_album_entries
       SET review_status='approved'
     WHERE id=v_entry_id;
  EXCEPTION WHEN OTHERS THEN denied := true;
  END;
  IF NOT denied THEN RAISE EXCEPTION 'FAIL: contributor self-approved an entry'; END IF;
END $block$;
RESET ROLE;

-- Outsider cannot review, list owner-only data, or change member roles.
SET ROLE authenticated;
SET request.jwt.claim.sub = '00000000-0000-4000-8000-00000000000f';
DO $block$
DECLARE denied boolean; v_entry_id uuid;
BEGIN
  SELECT id INTO v_entry_id FROM test_ids WHERE name='entry';
  denied := false;
  BEGIN
    PERFORM public.evermore_list_album_invitations('10000000-0000-4000-8000-000000000001');
  EXCEPTION WHEN OTHERS THEN denied := true;
  END;
  IF NOT denied THEN RAISE EXCEPTION 'FAIL: outsider listed invitations'; END IF;

  denied := false;
  BEGIN
    PERFORM public.evermore_list_shared_album_members('10000000-0000-4000-8000-000000000001');
  EXCEPTION WHEN OTHERS THEN denied := true;
  END;
  IF NOT denied THEN RAISE EXCEPTION 'FAIL: outsider listed members'; END IF;

  denied := false;
  BEGIN
    PERFORM public.evermore_review_shared_album_entry(
      v_entry_id,'approved','');
  EXCEPTION WHEN OTHERS THEN denied := true;
  END;
  IF NOT denied THEN RAISE EXCEPTION 'FAIL: outsider reviewed an entry'; END IF;

  denied := false;
  BEGIN
    PERFORM public.evermore_set_shared_album_member_role(
      '10000000-0000-4000-8000-000000000001',
      '00000000-0000-4000-8000-00000000000e','viewer');
  EXCEPTION WHEN OTHERS THEN denied := true;
  END;
  IF NOT denied THEN RAISE EXCEPTION 'FAIL: outsider changed a member role'; END IF;
END $block$;
RESET ROLE;

-- Only the owner can approve; approval makes the contributor entry visible to members.
SET ROLE authenticated;
SET request.jwt.claim.sub = '00000000-0000-4000-8000-00000000000d';
SELECT public.evermore_review_shared_album_entry(
  (SELECT id FROM test_ids WHERE name='entry'),'approved','Synthetic test approval');
RESET ROLE;
SET ROLE authenticated;
SET request.jwt.claim.sub = '00000000-0000-4000-8000-00000000000e';
DO $block$
DECLARE n integer; v_entry_id uuid;
BEGIN
  SELECT id INTO v_entry_id FROM test_ids WHERE name='entry';
  SELECT count(*) INTO n FROM public.evermore_shared_album_entries
    WHERE id=v_entry_id AND review_status='approved';
  IF n <> 1 THEN RAISE EXCEPTION 'FAIL: approved entry is not visible to member'; END IF;
END $block$;
RESET ROLE;

-- Wrong-email, revoked, and expired invitations must not be accepted.
SET ROLE authenticated;
SET request.jwt.claim.sub = '00000000-0000-4000-8000-00000000000d';
INSERT INTO test_invitation_tokens
SELECT 'wrong_email',public.evermore_create_album_invitation(
  '10000000-0000-4000-8000-000000000001','someone-else@example.invalid','viewer');
INSERT INTO test_invitation_tokens
SELECT 'revoked',public.evermore_create_album_invitation(
  '10000000-0000-4000-8000-000000000001','album-outsider@example.invalid','viewer');
INSERT INTO test_invitation_tokens
SELECT 'expired',public.evermore_create_album_invitation(
  '10000000-0000-4000-8000-000000000001','album-outsider@example.invalid','viewer');
INSERT INTO test_invitation_tokens
SELECT 'unverified',public.evermore_create_album_invitation(
  '10000000-0000-4000-8000-000000000001','unverified@example.invalid','viewer');
SELECT public.evermore_revoke_album_invitation(token)
FROM test_invitation_tokens WHERE name='revoked';
RESET ROLE;

SET ROLE authenticated;
SET request.jwt.claim.sub = '00000000-0000-4000-8000-00000000000f';
DO $block$
DECLARE denied boolean := false; v_token uuid;
BEGIN
  SELECT token INTO v_token FROM test_invitation_tokens WHERE name='wrong_email';
  BEGIN
    PERFORM public.evermore_accept_album_invitation(v_token);
  EXCEPTION WHEN OTHERS THEN denied := true;
  END;
  IF NOT denied THEN RAISE EXCEPTION 'FAIL: invitation accepted by wrong email'; END IF;

  denied := false;
  SELECT token INTO v_token FROM test_invitation_tokens WHERE name='revoked';
  BEGIN
    PERFORM public.evermore_accept_album_invitation(v_token);
  EXCEPTION WHEN OTHERS THEN denied := true;
  END;
  IF NOT denied THEN RAISE EXCEPTION 'FAIL: revoked invitation was accepted'; END IF;
END $block$;
RESET ROLE;

UPDATE public.evermore_shared_album_invitations
   SET expires_at=now()-interval '1 minute'
 WHERE token=(SELECT token FROM test_invitation_tokens WHERE name='expired');
SET ROLE authenticated;
SET request.jwt.claim.sub = '00000000-0000-4000-8000-00000000000f';
DO $block$
DECLARE denied boolean := false; v_token uuid;
BEGIN
  SELECT token INTO v_token FROM test_invitation_tokens WHERE name='expired';
  BEGIN
    PERFORM public.evermore_accept_album_invitation(v_token);
  EXCEPTION WHEN OTHERS THEN denied := true;
  END;
  IF NOT denied THEN RAISE EXCEPTION 'FAIL: expired invitation was accepted'; END IF;
END $block$;
RESET ROLE;

-- An account with the matching but unconfirmed email must not accept an invitation.
SET ROLE authenticated;
SET request.jwt.claim.sub = '00000000-0000-4000-8000-000000000010';
DO $block$
DECLARE denied boolean := false; v_token uuid;
BEGIN
  SELECT token INTO v_token FROM test_invitation_tokens WHERE name='unverified';
  BEGIN
    PERFORM public.evermore_accept_album_invitation(v_token);
  EXCEPTION WHEN OTHERS THEN denied := true;
  END;
  IF NOT denied THEN RAISE EXCEPTION 'FAIL: unconfirmed email accepted a family invitation'; END IF;
END $block$;
RESET ROLE;

-- Owner removal immediately revokes B's album and entry visibility.
SET ROLE authenticated;
SET request.jwt.claim.sub = '00000000-0000-4000-8000-00000000000d';
SELECT public.evermore_remove_shared_album_member(
  '10000000-0000-4000-8000-000000000001',
  '00000000-0000-4000-8000-00000000000e');
RESET ROLE;
SET ROLE authenticated;
SET request.jwt.claim.sub = '00000000-0000-4000-8000-00000000000e';
DO $block$
DECLARE n integer;
BEGIN
  SELECT count(*) INTO n FROM public.evermore_shared_albums;
  IF n <> 0 THEN RAISE EXCEPTION 'FAIL: removed member still sees album'; END IF;
  SELECT count(*) INTO n FROM public.evermore_shared_album_entries;
  IF n <> 0 THEN RAISE EXCEPTION 'FAIL: removed member still sees album entries'; END IF;
END $block$;
RESET ROLE;

\echo 'PASS: isolated shared-album owner/member/outsider, invitation, role, review, and removal checks.'
