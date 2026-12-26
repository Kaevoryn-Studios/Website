from pathlib import Path

page = Path("evermore-human-review-console.html").read_text()
migration = Path("supabase/migrations/20261226185804_evermore_human_review_console.sql").read_text()
wrapper = Path("supabase/migrations/20261226185820_evermore_review_rpc_public_wrapper.sql").read_text()
permission = Path("evermore-permission-center.html").read_text()
checks = {
    "review console exists and requires sign-in": "Human Review Console" in page and "signInWithPassword" in page,
    "reviewer role comes from server-managed app_metadata": "app_metadata?.evermore_reviewer===true" in page and "user_metadata" not in page.split("<script>")[1],
    "no self-service reviewer enrollment": "Do not attempt to self-assign access" in page,
    "queue only shows eligible submitted requests": "r.status==='submitted'" in page and "not_reviewed" in page,
    "review decisions use atomic RPC": "evermore_record_permission_review" in page,
    "limited approval is not processing authorization": "does not authorize media or AI processing" in page,
    "audit trail is visible to reviewers": "evermore_permission_review_events" in page and "reviewer_id" in page,
    "private function checks reviewer claim and auth uid": "auth.uid()" in migration and "app_metadata" in migration,
    "private function has fixed search path and is not public": "set search_path = ''" in migration and "revoke all on function private.record_evermore_permission_review" in migration,
    "public wrapper is invoker and authenticated-only": "security invoker" in wrapper and "from public, anon" in wrapper,
    "permission center links to reviewer console": "evermore-human-review-console.html" in permission,
    "no file upload or media capture": 'type="file"' not in page.lower() and "getUserMedia" not in page and "mediaDevices" not in page,
}
for label, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + label)
if not all(checks.values()):
    raise SystemExit(1)
