from pathlib import Path
import re

doc = Path("docs/evermore-quarantine-review-release.md").read_text(encoding="utf-8").lower()
# Normalize Markdown emphasis/code markers so formatting cannot break phrase checks.
doc = re.sub(r"[*_`]", "", doc)
checks = {
    "uploads remain disabled": "uploads remain disabled" in doc,
    "quarantine intake is server controlled": "server-controlled intake service" in doc,
    "signature validation is required": "magic bytes" in doc and "mime/signature mismatches" in doc,
    "scanner failures fail closed": "fail closed" in doc and "scanner timeout" in doc and "unknown verdict" in doc,
    "scan verdict binds exact digest and engine version": "exact object digest" in doc and "engine/version" in doc,
    "human review is distinct from legal authority": "not a substitute for subject consent" in doc,
    "release rechecks live authorization": "recheck every condition at release time" in doc,
    "withdrawal blocks access and release": "withdrawal immediately blocks new access and release" in doc,
    "deletion covers derivatives and backups": "derivatives" in doc and "backup-expiry evidence" in doc,
    "audit failure fails closed": "if audit recording fails, fail closed" in doc,
    "scanner vendor privacy terms are required": "data-processing terms" in doc and "model training" in doc,
    "cross-family isolation tests are required": "cross-family denials" in doc and "user a cannot reserve" in doc,
    "no storage upload URL is issued today": "does not accept bytes or issue a storage upload url" in doc,
}
for label, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + label)
if not all(checks.values()):
    raise SystemExit(1)
