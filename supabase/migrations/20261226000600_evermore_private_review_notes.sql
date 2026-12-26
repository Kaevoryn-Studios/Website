-- Keep moderation notes private to trusted server-side/database administration.
-- Shared album members may see review state, but never the owner's internal note.
revoke select on public.evermore_shared_album_entries from authenticated;
grant select (
  id,
  album_id,
  author_id,
  title,
  story,
  memory_date,
  memory_type,
  created_at,
  review_status,
  reviewed_by,
  reviewed_at
) on public.evermore_shared_album_entries to authenticated;
