# Platform roadmap

For the active stage, exact snapshot context and next actions, see
[the development checkpoint](next-steps.md).

This roadmap reflects the documented state of this repository. `Done` means
implemented and evidenced here; it does not imply framework compatibility or
production readiness. `Proposed` work is not implemented. Contract 1.0 remains an
unverified candidate. No milestone authorizes lab execution by itself.

## 1. Foundation review and contract compatibility

### Runnable foundation

- **Goal:** Keep the UI, read-only API, and offline contract checks usable without
  a database, worker, or lab.
- **Acceptance:** The read-only UI/API and offline schema/fixture validation
  exist; liveness is process-only, with no fake execution results or readiness
  claims.
- **Dependencies:** None.
- **Status:** Done.

### Joint framework and contract verification — proposed, synthetic only

- **Goal:** Verify candidate selection, input, revision, verdict, cleanup, and
  artifact mappings with the existing automation framework.
- **Acceptance:** Both repositories review synthetic positive/negative cases;
  record supported release pairs and evidence; resolve incompatibilities through
  versioned contract changes and compatibility guidance. No lab execution.
- **Dependencies:** Framework maintainers; runnable foundation.
- **Status:** Proposed.
- **Review evidence:** [Contract/framework comparison](../contracts/contract-framework-review-2026-11-19.md);
  framework main / 7.4.0 is the agreed baseline. Input UX, execution-summary-only
  display and per-execution viewer navigation via "My results" are agreed; beta viewer direction is
  accepted in ADR 0004. Compatibility evidence and final acceptance remain pending.
  Execution interfaces re-reviewed at main `03a847451c1e0ffc7a9c6a04a842392183b6d0d9`
  are unchanged from the historical comparison. Numeric testcase-ID constraints
  were corrected with synthetic coverage. Input/credential delivery, viewer
  message mapping and framework-side synthetic evidence remain blockers; no
  later milestone implementation has started.
  Candidate archive/viewer schemas and offline URL-policy validation were added
  for item 1; there is still no viewer UI/API or worker transport implementation.
  Credential provisioning controls are proposed in ADR 0006, not implemented.
  Runtime-input reference and immutable snapshot semantics were accepted in
  ADR 0007 without changing the execution-job message shape. Framework-side
  evidence remains pending, including required traffic-generator input metadata
  and a worker-local credential resolution path. A separately authorized
  contract-level follow-up added supplementary manifest schemas, synthetic
  fixtures, and test-only validation/materialization evidence; no production
  persistence, transport, frontend, or worker implementation is included.

## 2. Production architecture decisions

### User authentication and authorization — open decision

- **Goal:** Select the approved corporate identity integration, session model,
  and server-side authorization policy.
- **Acceptance:** An approved ADR records issuer/client ownership, roles,
  sessions, CSRF, logout, and authorization requirements; no invented IdP
  configuration.
- **Dependencies:** Organizational identity and security owners.
- **Status:** Proposed.

### Worker identity and transport — open decision

- **Goal:** Define worker enrollment, scoped identity, authenticated HTTPS,
  rotation/revocation, and assignment ownership.
- **Acceptance:** An approved ADR defines the machine-identity mechanism and
  security boundaries; worker identity is distinct from user and device
  credentials.
- **Dependencies:** Security/operations owners; accepted worker-initiated
  communication direction.
- **Status:** Proposed.

### Persistence, queue, and scheduling design — open decision

- **Goal:** Choose durable record/migration, transactional claim, lease/fencing,
  reconciliation, and scheduling semantics.
- **Acceptance:** Approved decisions cover idempotency, ordering, recovery,
  schedule timezones/misfires/overlap, and authorization rechecks. Lease expiry
  never implies safe retry or resource release.
- **Dependencies:** PostgreSQL is the agreed persistence technology; queue,
  scheduler, schema, and ORM choices remain open.
- **Status:** Proposed.

### Artifact storage and operations design — open decision

- **Goal:** Select storage, access, serving isolation, quotas, retention, backup,
  and deployment/operations approach.
- **Acceptance:** Approved decisions define sanitization before upload,
  verification, authorized access, HTML isolation, retention/deletion, and
  recovery. No storage or production deployment is claimed.
- **Dependencies:** Security, data, and operations owners.
- **Status:** Proposed.

## 3. Synthetic end-to-end execution flow

### Platform flow using synthetic evidence — proposed, no lab

- **Goal:** Exercise submission through queue/claim, event ingestion, and
  terminal reporting against a synthetic worker boundary.
- **Acceptance:** Tests cover duplicate and stale messages, ownership, errors,
  and separate lifecycle, verdict, cleanup, and report outcomes; synthetic
  evidence is clearly identified and cannot be mistaken for real results. No
  lab action or worker implementation is added to this repository.
- **Dependencies:** Milestones 1 and 2; agreed synthetic protocol behavior.
- **Status:** Proposed.

## 4. Controlled worker integration and execution visibility

### Approved worker integration — proposed

- **Goal:** Integrate the separately owned Automation VM worker through the
  approved authenticated, worker-initiated interface.
- **Acceptance:** Joint tests verify compatibility negotiation, identity and
  lease ownership, durable deduplication, event ordering, cancellation and
  recovery. Any non-disruptive lab exercise requires separate explicit
  authorization and safety approval; loss of contact does not trigger retry or
  release.
- **Dependencies:** Milestones 1–3; accepted identity/transport and persistence
  decisions; worker changes and evidence in the framework repository.
- **Status:** Proposed.

### Execution visibility — proposed

- **Goal:** Show authorized users durable execution and attempt history with
  progress and uncertainty represented accurately.
- **Acceptance:** UI/API state is derived from validated persisted evidence;
  stale events cannot regress current state; cancellation, completion, verdict,
  cleanup, and report outcomes remain distinct.
- **Dependencies:** Milestones 2 and 4.
- **Status:** Proposed.

## 5. Results, logs, and downloads

### Authorized artifact access — proposed

- **Goal:** Make approved results and sanitized artifacts available through the
  platform.
- **Acceptance:** Uploads are verified and associated with an authorized
  execution; list/download access is checked server-side; filenames and content
  are treated as untrusted. HTML reports remain download-only unless an isolated,
  reviewed serving origin is approved.
- **Dependencies:** Artifact decisions in milestone 2; milestone 4 integration
  evidence; retention and access policy.
- **Status:** Proposed.

### Results and log viewing — proposed

- **Goal:** Present result dimensions and approved logs without implying a pass
  from process completion or `EXECUTED`. For an authorized execution, provide
  **Open results** for its exact archive and **My results** for the user's
  authorized execution list. The worker starts the pyATS viewer only after a
  worker-pulled request; the platform validates its status and URL.
- **Acceptance:** The platform lists only executions the user is authorized to
  view and binds each viewer request to its execution, attempt, worker and
  framework-reported archive association. The framework-owned adapter starts
  `pyats logs view` for that exact archive, reports ready/failure/expiry and
  manages the viewer process lifetime. The platform never selects an archive by
  recency, supplies a path/command, or connects to the Automation VM over SSH.
  Views show universal-job `EXECUTED`/`ERROR` summaries, not testcase pass/fail;
  actual testcase results remain in the pyATS viewer. Viewer states do not alter
  execution, verdict, cleanup or report outcomes. Access is authorized and
  audited; beta network and viewer-risk controls in ADR 0005 apply.
- **Dependencies:** Milestone 2 authentication/worker transport and artifact
  access decisions; milestone 4 archive association and worker evidence.
- **Status:** Proposed.
- **Implementation sequencing:** Goal 1 (exact execution/attempt-to-archive
  association) is framework-owned prerequisite work. Goal 2 (start and manage the
  viewer for that association) is a framework-owned adapter consumed by this
  web-app feature. Defer platform API/UI implementation until authentication,
  persistence and worker transport are available. See
  [viewer requirements](features/pyats-log-viewer.md).

## 6. Scheduling, resource coordination, and later enhancements

### Durable schedules and resource coordination — proposed

- **Goal:** Add authorized one-time/recurring work and safe resource allocation.
- **Acceptance:** Firing rechecks authorization and creates ordinary durable
  executions; reservation conflicts, quarantine, operator recovery, timezone,
  misfire, duplicate, and overlap behavior follow approved decisions. Expired
  leases alone never free resources.
- **Dependencies:** Milestone 2 decisions; milestones 4 and 5 execution and
  recovery evidence.
- **Status:** Proposed.

### Later enhancements — proposed

- **Goal:** Consider saved profiles, approvals, notifications, comparisons, and
  TestRail integration after core safety and access controls.
- **Acceptance:** Each capability has an approved scope, authorization and data
  handling rules, and tests; TestRail identifiers remain separate from platform
  execution identity.
- **Dependencies:** Core milestones and relevant organizational/product
  decisions.
- **Status:** Proposed.

See the [architecture](architecture.md), [security requirements](security.md),
[decisions](decisions/README.md), and [contract status](../contracts/README.md)
for authoritative boundaries and unresolved details.
