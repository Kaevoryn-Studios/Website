-- Add minimal labels and a server-controlled review marker for the EVERMORE Permission Center.
-- Browser clients can create and withdraw requests, but cannot mark them reviewed or approved.
alter table public.evermore_permission_requests
  add column if not exists subject_label text null,
  add column if not exists authority_reference text null,
  add column if not exists review_status text not null default 'not_reviewed',
  add column if not exists reviewed_at timestamptz null;
alter table public.evermore_permission_requests
  add constraint evermore_permission_subject_label_length
    check (subject_label is null or char_length(subject_label) <= 120),
  add constraint evermore_permission_authority_reference_length
    check (authority_reference is null or char_length(authority_reference) <= 160),
  add constraint evermore_permission_review_status_check
    check (review_status in ('not_reviewed', 'needs_information', 'approved_limited', 'declined'));
comment on column public.evermore_permission_requests.subject_label is
  'Optional short label to help the owner identify the subject; avoid sensitive personal details.';
comment on column public.evermore_permission_requests.authority_reference is
  'Optional reference to an authority document held elsewhere; no document or proof is uploaded or verified here.';
comment on column public.evermore_permission_requests.review_status is
  'Server-controlled review marker. Browser clients cannot update this column. not_reviewed does not imply a review service is active.';
comment on column public.evermore_permission_requests.reviewed_at is
  'Timestamp for a future trusted review workflow; not writable by browser clients.';
grant insert (subject_label, authority_reference)
  on public.evermore_permission_requests to authenticated;
