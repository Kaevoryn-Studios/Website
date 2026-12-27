# EVERMORE secure media — implementation blueprint

Status: **design complete enough to estimate; production implementation blocked.** This document translates the readiness audit into an engineering contract. It does not authorize uploads, create Storage policies, deploy an Edge Function, or claim a scanner exists.

## Non-negotiable architecture

- Keep `evermore-private` private and keep all browser Storage policies absent.
- Browser clients never receive a service-role/secret key, raw object path, scanner credential, or general-purpose Storage token.
- All privileged operations are server-side and use the verified Supabase Auth subject (`sub`) as the account identity. Never authorize from editable user metadata or a caller-supplied owner ID.
- Quarantine and released family media are separate lifecycle states. A clean scan is necessary, not sufficient, for release.
- Fail closed on any missing permission, authority evidence, scanner result, timeout, integrity mismatch, or audit-write failure.
- No AI processing, transcription, face/voice analysis, voice cloning, likeness generation, or interactive memorial experience is included in this intake release.

## Proposed request flow

1. **Create intake reservation** — authenticated request includes only a permission-request identifier, declared purpose, declared content type, and byte count. Server checks the signed-in account, active purpose-specific permission, independent authority review, quota, rate limit, supported format, and size ceiling. Client cannot choose bucket or path.
2. **Reserve immutable identity** — server creates a random asset ID and random object key under the authenticated account prefix. It records a pending registry row and append-only event before authorizing transfer. Duplicate/replayed reservation requests are idempotent.
3. **Transfer to quarantine** — server issues one object-specific, short-lived upload capability only after reservation. It cannot list, read, overwrite, or delete other objects. The upload completion callback is not trusted as proof of valid content.
4. **Validate bytes** — isolated worker reads the quarantined object, checks actual file signatures and parser validity, rejects mismatched declarations, polyglots, malformed images, archives, executables, unsupported codecs and oversized decoded dimensions/durations, and computes SHA-256. Browser MIME and filename are untrusted.
5. **Scan** — a separately selected malware scanning service runs in an isolated, resource-limited environment with strict timeout and no outbound network by default. A signed/ authenticated result is bound to asset ID and SHA-256. Only an explicit clean result for the same digest can proceed. Error, timeout, unknown, skipped, or digest mismatch means blocked/quarantined.
6. **Human release review** — a different authorized reviewer confirms authority, scope, file type, and intended use. No self-approval. Reviewer decision is an auditable event and does not grant permission for other purposes.
7. **Private retrieval** — every read checks account membership, asset ownership, current permission, lifecycle state, retention and any withdrawal/revocation. A short-lived signed URL is created only after checks; never cache it as a durable share link.
8. **Withdrawal and deletion** — immediately revoke future access and signed-token issuance, mark deletion pending, remove the object using Storage APIs, verify absence, record evidence, and apply documented backup expiry/legal-hold rules. Never delete Storage metadata directly with SQL.

## State machine

Allowed lifecycle transitions must be explicit and server-owned:

- `reserved → quarantined` only after the upload is fully received.
- `quarantined → validating` only by the processing worker.
- `validating → scan_pending` only after format validation and digest creation.
- `scan_pending → scan_clean` only after an authenticated clean result for the exact digest.
- `scan_pending → blocked` on malware, scanner failure, timeout, malformed result, or digest mismatch.
- `scan_clean → review_pending` only after permission and authority checks are current.
- `review_pending → released` only after independent human approval.
- Any active state may move to `deletion_pending` on withdrawal, retention expiry, account closure, incident response, or authorized deletion.
- `deletion_pending → deleted` only after object absence is verified and the event is recorded.
- No client may directly write lifecycle or scan states. No state may be skipped by a client-supplied value.

The existing registry is server-only. Any schema change must preserve private-schema isolation, RLS, revoked client grants, append-only audit events, and least privilege. Avoid SECURITY DEFINER unless a reviewed requirement proves it necessary; any such function must be private, fixed-search-path, explicit about `auth.uid()`, and have EXECUTE revoked from PUBLIC/anon/authenticated.

## Required independent controls

- **Permissions:** versioned, purpose-specific, time-bounded grants; record the exact terms version and actor; support withdrawal; do not infer authority from family relationship or reviewer status.
- **Identity:** verified JWT, MFA policy, rate limits, abuse throttling, session/recovery hardening, leaked-password protection enabled and verified.
- **Upload capability:** exact bucket/object, one-time or narrowly reusable, short expiry, no overwrite, server-generated key, maximum bytes enforced at the bucket and server.
- **Validation:** allowlist actual formats; inspect signatures and parse in a sandbox; limit dimensions, frames, duration, decompression ratio, memory, CPU and wall-clock time.
- **Scanner:** select and contract an actual scanner before implementation. Define its isolation boundary, data handling, retention, region, subprocessors, service authentication, signed result format, availability, alerting and cost. Do not invent a provider or mark a missing scanner as clean.
- **Review:** separate permission/authority review from technical scan and from final release review; prohibit self-approval; require evidence and reviewer identity.
- **Privacy:** data minimization, purpose limitation, retention schedule, export, deletion, backup expiry, legal holds, breach response and transparent notices.
- **Operations:** alerts for stuck quarantine, scan failures, unusual upload volume, access denials and deletion failures; tested restore and incident runbooks; independent security review.

## Adversarial acceptance test matrix

Do not launch until automated tests and independent review prove all of these:

| Test | Required result |
| --- | --- |
| Missing, expired, malformed or wrong-audience JWT | Reject before creating a reservation |
| Caller supplies another account's ID, bucket or object key | Ignore/reject; identity and path come from server |
| Permission is withdrawn between reservation and upload completion | Block release and revoke access |
| Purpose differs from permission scope | Reject |
| Family relationship only; no documented authority review | Reject |
| Oversized bytes, false MIME, extension spoof, malformed/polyglot file | Reject and retain blocked audit evidence |
| Scanner offline, timeout, error, unsigned result or wrong digest | Fail closed; never mark clean |
| Same reservation replayed or completion callback duplicated | Idempotent; no duplicate release |
| Reviewer is uploader or lacks reviewer claim | Reject review action |
| Account A requests Account B asset or guesses object key | Deny without revealing whether asset exists |
| Signed URL expired or permission withdrawn | No new URL; previously issued URL exposure window is bounded and documented |
| Delete request with object already absent / Storage error | Verify and reconcile safely; never claim deletion before confirmation |
| Audit event cannot be persisted | Abort privileged transition |

## Launch gates and evidence

- **A — Account and authority:** Auth settings evidence, MFA/recovery/rate-limit review, legal/authority workflow, permission-version tests.
- **B — Quarantine:** chosen scanner and data-processing review, server-side JWT tests, private object reservation, upload capability expiry, signature/size/digest validation, scanner fail-closed tests in a separate non-production project.
- **C — Release and retrieval:** independent review workflow, cross-account isolation tests, permission re-checks, signed URL expiry and revocation-window tests.
- **D — Lifecycle and operations:** withdrawal/deletion/backup-expiry drills, incident response, monitoring, restore test, privacy/terms review, independent security sign-off.

Every gate needs dated evidence, an owner, and an explicit approval. A passing website CI job is not a security certification.

## Decisions still required before production code

1. Select and approve the scanner service and its data-processing terms.
2. Confirm the lawful authority/consent model and have it independently reviewed.
3. Resolve the Auth plan blocker without an unapproved charge: the connected Supabase organization is currently Free, and current Supabase docs place leaked-password protection on Pro and above. Keep production media intake disabled unless the owner explicitly approves an eligible plan; then complete Auth hardening in an authorized admin session and capture verification evidence.
4. Confirm retention periods, backup expiry, deletion service levels and incident contacts.
5. Approve a separate non-production Supabase project/bucket for end-to-end security testing.

Until those decisions are documented and Gates A–D pass, keep the intake page local-only and do not deploy an upload endpoint or create Storage object policies.

## Supabase-specific implementation notes

- Private bucket downloads with a user JWT remain subject to Storage RLS; signed URLs bypass policy checks until expiry. Keep the bucket private and treat signed URL lifetime as an exposure window.
- Storage denies file operations until a policy permits them. Do not create broad owner-facing policies as a shortcut; the chosen design is server-mediated quarantine.
- Storage signed URL tokens require a valid expiration claim on current releases. Any future token design must include and test expiry.
- Use Supabase Storage APIs for object lifecycle; never delete Storage objects by deleting metadata rows in SQL.
