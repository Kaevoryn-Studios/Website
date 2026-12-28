from pathlib import Path
import re

workflow_dir = Path(".github/workflows")
workflow_files = sorted(workflow_dir.glob("*.yml")) + sorted(workflow_dir.glob("*.yaml"))
uses_pattern = re.compile(r"^\s*uses:\s*([^\s#]+)", re.MULTILINE)
sha_pattern = re.compile(r"^[^@]+@[0-9a-f]{40}$")

failures = []
checked = 0

for path in workflow_files:
    source = path.read_text(encoding="utf-8")
    if not re.search(r"(?m)^permissions:\s*\n(?:[ \t]+[^\n]*\n)*?[ \t]+contents:\s*read\s*$", source):
        failures.append(f"{path}: explicit contents: read workflow permissions are required")

    for reference in uses_pattern.findall(source):
        checked += 1
        if not sha_pattern.fullmatch(reference):
            failures.append(f"{path}: action is not pinned to a full commit SHA: {reference}")

if not workflow_files:
    failures.append("No GitHub Actions workflow files were found")

if failures:
    for failure in failures:
        print("FAIL: " + failure)
    raise SystemExit(1)

print(f"PASS: {len(workflow_files)} workflow files declare contents: read")
print(f"PASS: all {checked} third-party action references use full 40-character commit SHAs")
