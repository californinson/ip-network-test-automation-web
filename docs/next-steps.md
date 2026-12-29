# Next steps — active development checkpoint

**Last updated:** 2026-12-29 (clean-copy CI verification)
**Milestone:** 1 — joint framework and contract verification (synthetic only)
**Active stage:** platform-side offline checks passing; joint framework evidence pending
**Web snapshot:** `feature/platform-foundation`. Clean-copy CI verified the tree
starting from `607309c` with the restored test assets in this change.
**Worker contract:** 1.0 candidate, compatibility unverified

Read this file first at session start. Verify branch, HEAD, working tree and the
relevant source before relying on it. Update it at handoff; append history to
[session logs](session-log/README.md), not to this checkpoint. Use
[Copilot workflow](copilot-workflow.md) for the start/finish procedure.

## Current session objective and baseline

The rebuilt test-only runtime-input helper binds authorization to the exact
execution, attempt, testcase/vendor/OS, requested framework revision, catalogue
digest and snapshot references and digest. It checks manifests and exact bytes
before parsing or creating a private temporary directory. Tests cover two
concurrent attempts using the same snapshot with independent local writes and
cleanup. The YAML policy is limited to synthetic fixtures. Release and
compatibility evidence must identify exact source revisions.

## Implemented versus planned

| Area | Current evidence |
| --- | --- |
| Frontend | Connectivity page with real liveness/version checks; no business feature UI |
| Backend | `GET /api/health/live` and `GET /api/version` only as application routes; pure viewer helpers are not endpoints |
| Contracts | 1.0 candidate; execution/viewer schemas plus supplementary runtime-input manifest schemas; offline fixtures and test-only synthetic verification |
| Viewer | Candidate archive/request/status schemas and pure URL/binding/deadline checks; Goal 1 exact archive association is framework-owned prerequisite; Goal 2 authorized platform start/status flow and framework adapter deferred |
| Authentication | Not implemented; ADR 0005 is a conditional beta viewer risk acceptance, not an authentication waiver |
| Persistence | PostgreSQL agreed; ORM, migration and queue designs not chosen |
| Worker | No implemented platform transport, dispatch or verified interoperability |

## Ordered next actions

1. Define the first web demo around one synthetic testcase, from selection
   through execution status to a generated result archive.
2. Framework owner completes separate synthetic adapter/generator and
   runtime-input evidence listed in the [contract review](../contracts/contract-framework-review-2026-11-19.md#framework-side-work-still-required-separate-repository-not-performed),
   applying ADR 0007. Define required traffic-generator input metadata and a
   worker-local credential resolution path; record exact tested revisions.
   No framework change or lab execution is authorized here.
3. Confirm ADR 0005 control C2 workstation access and C5 session limits/port
   range, and complete owner approval evidence before any beta viewer use with
   lab data. No operational viewer work yet.
4. Only after milestone 1 acceptance, address milestone 2 decisions below.
   Start a platform persistence skeleton only after the relevant decision is
   accepted; no execution features or live lab access in the current stage.

## Open decisions and blockers

| Decision | Status / gate |
| --- | --- |
| Persistence | ORM, migrations, schema approach; new ADR (next available number, currently 0008) |
| Queue/scheduling | Transactional claims, lease ownership, recovery and reservation rules |
| Authentication | Corporate OIDC target; beta local accounts not yet approved |
| Worker identity/transport | Authentication, protocol and exact supported revisions |
| Artifact storage/serving | Authorization, checksums, sanitization, retention |
| Credentials | ADR 0006 Proposed; key ownership, storage, delivery, isolation and retention unresolved; no collection |
| Beta viewer | ADR 0005 C2/C5 and approval evidence pending; review 2027-03-01, expiry 2027-06-01 |

## Cross-repository context

- Agreed comparison baseline: framework main `03a847451c1e0ffc7a9c6a04a842392183b6d0d9`,
  7.4.0, as recorded in the [historical review](../contracts/contract-framework-review-2026-11-19.md).
- Supplied reference snapshot: `web_app_support`, HEAD
  `541673380af0083839fb25e8412f6df8539205e2`, local changes present. This is not
  a replacement for the agreed main baseline. Do not infer compatibility or
  implementation from a branch name. The framework is read-only in this review.
- Platform owns candidate schemas and future authorization/UI; framework owns
  actual pyATS execution, exact archive association and worker adapter. No
  framework changes authorized by this checkpoint.

## Validation status

- 2026-12-29: a fresh copy with no installed project dependencies passed all
  backend and frontend CI commands on macOS with the pinned toolchains and
  cached packages. Backend ran 201 tests and built the sdist and wheel.
  Frontend ran 11 tests and built the static app.

- 2026-12-29: rebuilt runtime-input helper verified with 171 focused contract
  tests and 201 tests in the full backend CI sequence. Lock validation, frozen
  sync, Ruff lint/format, mypy, and sdist and wheel builds passed on macOS with
  Python 3.12.16 and uv 0.13.9.

- 2026-12-29: local CI commands passed with Python 3.12.16 and uv 0.13.9
  (lock check, frozen sync, Ruff lint/format, mypy, 160 tests and Python package
  build) and Node 24.22.3/npm 11.19.1 (clean install, lint, type-check, 11 tests
  and production build). These were local macOS runs.

The entries below record earlier sessions, including worktrees with untracked
helpers. Use the current checks above for this checkout.

- 2026-12-04 (this session): pinned Python 3.12.4, uv 0.13.9, Node 24.22.3
  and bundled npm 11.19.1 checks completed. Backend API/contract suite:
  162 passed; separate contract suite: 103 passed; Ruff lint/format and mypy
  passed; Python sdist/wheel built. Frontend lint, type-check, 11 tests and
  production build passed. Exact commands and results are in the December
  session log.
- Direct backend and frontend-proxied health/version HTTP requests all returned
  the expected responses. No local foundation verification blockers remain.
- Resolved the npm audit finding: frontend lockfile now pins patched
  `cross-spawn` 7.1.2; `npm audit --audit-level=low` reports zero vulnerabilities.
- These checks do not verify framework-side support or compatibility.
- 2026-12-04 runtime-input contract follow-up: added schemas for immutable
  parameter-set and credential-free inventory manifests, byte-matched synthetic
  fixtures, and test-only YAML validation/reference-binding/integrity and
  private per-attempt materialization helpers. Presence/absence, empty required
  and optional files, unsafe YAML, known prohibited credential fields,
  attempt/testcase/catalogue binding, digest failures, concurrent workspaces and
  cleanup are covered. Focused contract suite: 145 passed; complete backend
  suite: 204 passed. Ruff lint/format, mypy, `uv lock --check`, and `uv build`
  passed with the pinned Python 3.12.4/uv 0.13.9 toolchain. These helpers are
  test-only: they do not prove complete provider-specific YAML/secret policy,
  production authorization, persistence, transport, worker behavior or
  framework compatibility. Framework-side exact-revision synthetic verification
  remains pending, especially traffic-generator requirement metadata and a safe
  worker-local credential-resolution path. No framework source or live tests
  were changed or run.
- 2026-12-04 read-only review: rechecked repository instructions, checkpoint,
  architecture, security, ADR index and relevant ADRs, contract/development
  docs, framework comparison, and staged/unstaged/untracked state at
  `feature/platform-foundation` / `e4204c5b01eec1245b6d56ee08e0967adbb608c4`.
  Found three test-helper issues, recorded in the session log: authorization
  binding omits vendor/OS/requested revision; endpoint allowlisting checks
  hostname but not scheme/port; public helper annotation gives a four-field
  binding while runtime verification uses six. No changes were made to code,
  tests, schemas, staging, or framework files during review.
- Review verification: `cd backend && ../.tools/python/bin/uv run --frozen
  pytest -q` — 204 passed; Ruff check and format-check passed; mypy passed;
  `git diff --check` passed. Lock/build checks were not rerun during review;
  their prior contract-session evidence is recorded above. No frontend,
  framework, integration, or live lab/security checks were run.
- Follow-up bug fix: authorization bindings now include testcase ID, vendor,
  OS, requested framework revision, catalogue digest, execution/attempt IDs,
  and both runtime-input references. Endpoint fields now accept only exact
  allowlisted hostnames (no scheme, port, path, query or fragment), and the
  binding type alias matches the nine-field tuple. Synthetic regressions cover
  altered selection/revision and endpoint scheme/port/path. See the latest
  session-log entry for validation. This remains test-only, not production
  authorization or destination policy.
- 2026-12-04 contract mapping review: the catalogue schema accepted a synthetic
  uppercase/underscore testcase ID that the job schema rejected. The candidate
  job ID constraint and synthetic cross-schema coverage now align with all
  catalogue-accepted forms. `164` backend/API/contract tests, Ruff lint/format,
  and mypy passed. This candidate constraint expansion does not establish that
  the framework emits those IDs or that its adapter accepts them.
- Remaining framework-side evidence is enumerated in the contract review:
  catalogue cleanliness, allowlisted selection, runtime-input resolution,
  revision/environment checks, status/cleanup mapping, durable identity/events,
  actual archive association/checksum and the viewer adapter. No framework files
  or lab systems were changed or exercised. ADR 0005 C2/C5 remain unconfirmed.
- Historical evidence only: on 2026-12-03, 154 focused viewer/contract tests
  passed using Python 3.13.5 (not the required 3.12); on 2026-12-04 before the
  pinned-toolchain rerun, 103 contract tests passed using Python 3.12.4. Those
  results are not substitutes for the current-session checks above or for
  framework interoperability evidence.
- 2026-12-04 runtime-input decision: owner approved ADR 0007. Exact semantics
  cover immutable parameter-set manifests, `parameter_set_sha256`, immutable
  credential-free inventory references, required/optional file behavior,
  per-attempt worker materialization, and fail-closed input errors. The supplied
  Automation Framework worktree was at `6fd05a9563d2a7e9abc301906a3129f810af67d6`;
  reviewed execution/input source files match the agreed baseline
  `03a847451c1e0ffc7a9c6a04a842392183b6d0d9`. The framework repository was
  read-only. Its catalogue lacks traffic-generator requirement metadata, and
  its provider examples place credentials inline in `trafficgen.yaml`; a
  worker-local resolution design and joint synthetic evidence remain blockers.
  No candidate schema change or production implementation was made. No tests
  were run for this documentation/decision update.

## Read next (task-specific context)

- [Roadmap](roadmap.md), [architecture](architecture.md), [security](security.md),
  [ADR index](decisions/README.md) and relevant accepted/proposed records.
- [Contract semantics](../contracts/README.md), `contracts/v1/`,
  `tests/contract/`, `backend/src/network_test_platform/viewer.py`,
  `backend/tests/test_viewer.py` for candidate mapping work.
- [Viewer feature](features/pyats-log-viewer.md) for Goal 1/2, ADR 0004/0005;
  ADR 0006 before considering any credential handling.

**Out of scope now:** operational viewer endpoints/UI, worker transport, lab
execution, real credentials, production rollout, and framework repository edits.
