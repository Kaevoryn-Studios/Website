# EVERMORE Step 9: GitHub Actions supply-chain hardening

## Scope

This change hardens the repository's two GitHub Actions workflows without adding services, secrets, permissions, or paid infrastructure.

## Immutable action references

Both workflow files now pin each external action to a full 40-character commit SHA rather than a movable version tag:

- `actions/checkout` v4: `11d5960a326750d5838078e36cf38b85af677262`
- `actions/setup-python` v5: `a26af69be951a213d495a4c3e4e4022e16d87065`

The referenced commits were verified against the corresponding upstream Git tag refs before updating the workflows. Version comments are retained for human readability.

Affected workflows:

- `.github/workflows/website-smoke.yml`
- `.github/workflows/creator-realm-check.yml`

## Least-privilege workflow permissions

Both workflows explicitly declare:

```yaml
permissions:
  contents: read
```

No write token permissions, deployment credentials, or secrets were added.

## Automated regression guard

`scripts/github_actions_pinning_smoke.py` checks every workflow in `.github/workflows` and fails if:

- a workflow does not explicitly declare `contents: read`;
- an external `uses:` reference is not pinned to a full 40-character commit SHA.

The website smoke workflow runs this guard in CI.

## Deliberate limits and follow-up

- Runner image `ubuntu-latest` remains a moving GitHub-hosted image.
- Playwright is installed with `pip install playwright` rather than from a repository lockfile; pinning and maintaining the browser/package pair is a separate dependency-management task.
- Action pins need periodic review and deliberate updates when upstream security fixes are released.
- This change does not change EVERMORE data access, Supabase configuration, Storage, media intake, or production records.

## Release safety status

- Real media uploads remain disabled. The existing no-launch guard and media-intake release gate remain in CI.
- Two-account privacy acceptance testing remains pending until an isolated non-production environment and two separate test identities are available.
- Supabase leaked-password protection remains a separate plan limitation on the current Free tier; no paid upgrade was made.
- The repository's `Protect main` ruleset is active and requires pull requests, conversation resolution, and both required CI checks.

## Verification record

- Source tag refs were read from the official `actions/checkout` and `actions/setup-python` repositories before pinning.
- The new CI guard is included in the required website smoke workflow.
- CI results for this pull request are the final verification gate; no production Supabase or website data was modified by this change.
