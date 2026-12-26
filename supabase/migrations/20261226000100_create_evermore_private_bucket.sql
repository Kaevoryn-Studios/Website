-- EVERMORE private media storage foundation.
-- This creates an empty private bucket only. No storage.objects policies are
-- added here, so client uploads, reads, listings, and deletes remain denied.
-- Do not enable uploads until authentication, consent review, retention,
-- deletion, and owner-scoped RLS policies have been implemented and tested.

insert into storage.buckets (
  id,
  name,
  public,
  file_size_limit,
  allowed_mime_types
)
values (
  'evermore-private',
  'evermore-private',
  false,
  20971520,
  array[
    'image/jpeg',
    'image/png',
    'image/webp',
    'audio/mpeg',
    'audio/wav',
    'audio/mp4',
    'audio/x-m4a',
    'video/mp4',
    'video/quicktime'
  ]::text[]
)
on conflict (id) do nothing;
