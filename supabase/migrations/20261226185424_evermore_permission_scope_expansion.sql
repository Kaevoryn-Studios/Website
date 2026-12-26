-- Expand EVERMORE permission request scopes for the owner-facing Permission Center.
-- This remains request metadata only: no consent proof, identity verification, or processing authorization.
alter table public.evermore_permission_requests
  drop constraint if exists evermore_permission_requests_permission_type_check;
alter table public.evermore_permission_requests
  add constraint evermore_permission_requests_permission_type_check
  check (permission_type in (
    'family_archive','photo_likeness','voice','video','ai_derivative','family_sharing','public_sharing'
  ));
comment on column public.evermore_permission_requests.permission_type is
  'Requested use scope only. A submitted row is not legal consent, verified authority, reviewer approval, or permission to process media.';
comment on column public.evermore_permission_requests.grantor_role is
  'Requester-stated relationship/role only; it is not identity verification or proof of legal authority.';
comment on column public.evermore_permission_requests.policy_version is
  'Version label for the notice shown at submission; it does not prove the notice was legally accepted.';
comment on table public.evermore_permission_requests is
  'Owner-scoped metadata for specific EVERMORE permission requests and withdrawals. No media or identity documents are stored. Requests are not proof of consent, identity, legal authority, or review approval. No processing is authorized by submission.';
