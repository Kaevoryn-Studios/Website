from pathlib import Path

page = Path("evermore-evidence-ledger.html").read_text()
timeless = Path("evermore-timeless.html").read_text()
migration = Path("supabase/migrations/20261226000800_evermore_persistent_evidence_sources.sql").read_text()
checks = {
    "persistent ledger page exists": "EVERMORE Evidence Ledger" in page,
    "requires authenticated account": "signInWithPassword" in page and "auth.getSession" in page,
    "saves evidence source metadata": "evermore_evidence_sources" in page and "source_title" in page,
    "supports provenance and confidence": "evidence_status" in page and "origin_note" in page,
    "rights labels are not legal proof": "not proof of legal authority or consent" in page,
    "no media upload input": 'type="file"' not in page.lower(),
    "no voice cloning or media capture": "getUserMedia" not in page and "mediaDevices" not in page,
    "TIMELESS links persistent ledger": 'href="evermore-evidence-ledger.html"' in timeless,
    "database RLS enabled": "enable row level security" in migration.lower(),
    "anonymous access revoked": "revoke all on public.evermore_evidence_sources from anon, public" in migration.lower(),
    "owner-scoped policies": migration.count("(select auth.uid()) = owner_id") >= 4,
}
for label, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + label)
if not all(checks.values()):
    raise SystemExit(1)
