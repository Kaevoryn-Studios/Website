-- Expose only an invoker wrapper through the Data API; authorization stays in private function.
create or replace function public.evermore_record_permission_review(
  p_request_id uuid,
  p_decision text,
  p_note text default null
)
returns boolean
language sql
security invoker
set search_path = ''
as $$
  select private.record_evermore_permission_review(p_request_id, p_decision, p_note);
$$;
revoke all on function public.evermore_record_permission_review(uuid,text,text) from public, anon;
grant execute on function public.evermore_record_permission_review(uuid,text,text) to authenticated;
comment on function public.evermore_record_permission_review(uuid,text,text) is
 'Public Data API invoker wrapper for the private reviewer-only atomic decision function. The private function enforces server-managed reviewer app_metadata.';
