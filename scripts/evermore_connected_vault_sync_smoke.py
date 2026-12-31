#!/usr/bin/env python3
"""Static safety contract for EVERMORE Connected Memory Vault sync."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
page = (ROOT / "evermore-vault.html").read_text(encoding="utf-8")
sync = (ROOT / "evermore-vault-sync.js").read_text(encoding="utf-8")
sql = (ROOT / "supabase/migrations/20261226000200_create_evermore_text_vault.sql").read_text(encoding="utf-8").lower()
worker = (ROOT / "evermore-companion-sw.js").read_text(encoding="utf-8").lower()


def require(ok, message):
    if not ok:
        raise SystemExit(f"FAIL: {message}")
    print(f"PASS: {message}")


for phrase in (
    'id="sync-vault"',
    'id="vault-sync-status"',
    'evermore-vault-sync.js',
    "window.evermoreVaultSyncNow",
    "window.evermoreVaultSyncState",
    "new CustomEvent('evermore-vault-sync'",
    "client.from('evermore_collections').select",
    "client.from('evermore_memories').select",
):
    require(phrase in page, f"Vault exposes connected cloud sync contract: {phrase}")

for phrase in (
    "navigator.onLine",
    "addEventListener('online'",
    "addEventListener('offline'",
    "detail.state === 'syncing'",
    "detail.state === 'synced'",
    "detail.state === 'error'",
    "window.evermoreVaultSyncNow()",
):
    require(phrase in sync, f"Sync control handles state safely: {phrase}")

require("localstorage" not in sync.lower(), "sync helper does not persist private records in localStorage")
require("indexeddb" not in sync.lower(), "sync helper does not add a private IndexedDB store")
require("caches." not in sync.lower() and "serviceworker" not in sync.lower(), "sync helper does not cache private records")
require('type="file"' not in page, "Memory Vault still has no media file upload input")
require("owner_id = (select auth.uid())" in sql, "collection and memory RLS remains owner-scoped")
require("enable row level security" in sql, "both private text tables retain RLS")
require("authenticated" in sql and "to anon" not in sql, "Vault grants remain limited to authenticated accounts")
require("authenticated pages" in worker and "family records" in worker and "api responses" in worker, "companion service worker explicitly excludes private records and API responses")
require("cache.addall([shell_url, style_url, icon_url])" in worker, "offline cache remains limited to the public shell, stylesheet, and app icon")
require("url.href !== icon_url" in worker, "offline fetch handler only admits the explicit public app icon")

print("EVERMORE Connected Memory Vault sync safety contract passed.")
