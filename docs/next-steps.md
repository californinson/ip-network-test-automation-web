# Next steps — active development checkpoint

**Last updated:** 2026-12-04 (explicit catalogue cleanliness)
**Milestone:** 1 — joint framework and contract verification (synthetic only)
**Active stage:** offline candidate mapping and validation; framework-side evidence pending
**Web snapshot:** `feature/platform-foundation` / `45de01c4598cfdbaa39d8988c98f05dbc7e30ece` (HEAD at this task's start, equal to `origin/feature/platform-foundation`; candidate contract changes remain unverified)
**Worker contract:** 1.0 candidate, compatibility unverified

Read this file first at session start. Verify branch, HEAD, working tree and the
relevant source before relying on it. Update it at handoff; append history to
[session logs](session-log/README.md), not to this checkpoint. Use
[Copilot workflow](copilot-workflow.md) for the start/finish procedure.

## Current session objective and baseline

Preserve the existing candidate contract/viewer work and finish milestone 1's
joint synthetic evidence before starting persistence or operational features.
At this task's start, the branch was at the snapshot above, with no staged or
unstaged tracked changes and 17 untracked files. The catalogue candidate now
requires explicit `dirty: false`; this is a candidate wire-constraint change,
not evidence that the framework generator reports cleanliness correctly.
Framework-side support and compatibility remain unverified. The owner must
decide how to retain and commit the other untracked baseline. Release and
compatibility evidence must identify exact source revisions.

## Implemented versus planned

| Area | Current evidence |
| --- | --- |
| Frontend | Connectivity page with real liveness/version checks; no business feature UI |
| Backend | `GET /api/health/live` and `GET /api/version` only as application routes; pure viewer helpers are not endpoints |
| Contracts | 1.0 candidate; eight schema files including common definitions; synthetic fixtures and offline validation |
| Viewer | Candidate archive/request/status schemas and pure URL/binding/deadline checks; Goal 1 exact archive association is framework-owned prerequisite; Goal 2 authorized platform start/status flow and framework adapter deferred |
| Authentication | Not implemented; ADR 0005 is a conditional beta viewer risk acceptance, not an authentication waiver |
| Persistence | PostgreSQL agreed; ORM, migration and queue designs not chosen |
| Worker | No implemented platform transport, dispatch or verified interoperability |

## Ordered next actions

1. Owner decides whether/how to commit the reviewed untracked work, keeping
   Copilot context-management files separate from application/contract changes.
   The unreferenced `copilot_workflow.png` was not assigned to a commit. Do not
   auto-stage or stash.
2. Run the exact pinned CI checks in [development.md](development.md#checks-used-by-ci)
   locally or in approved CI; record commands, revisions and results.
3. Agree synthetic protocol, archive association evidence and non-secret input
   mapping with framework maintainers. Resolve credential delivery restrictions;
   obtain positive and negative framework-side mapping evidence for exact revisions.
   This is a coordination dependency, not permission to edit the framework here.
4. Confirm ADR 0005 control C2 workstation access and C5 session limits/port
   range, and complete owner approval evidence before any beta viewer use with
   lab data. No operational viewer work yet.
5. Only after milestone 1 acceptance, address milestone 2 decisions below.
   Start a platform persistence skeleton only after the relevant decision is
   accepted; no execution features or live lab access in the current stage.

## Open decisions and blockers

| Decision | Status / gate |
| --- | --- |
| Persistence | ORM, migrations, schema approach; new ADR (next available number, currently 0007) |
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

- 2026-12-03: 154 focused viewer/contract tests passed using available Python
  3.13.5, not the required Python 3.12; command (from root):
  `PYTHONPATH=backend/src python -m pytest -q backend/tests/test_viewer.py tests/contract`.
- 2026-12-04: `backend/.venv/bin/python -m pytest -q tests/contract` from root:
  103 passed using Python 3.12.4. This verifies offline schema/fixture behavior,
  not framework-side support or compatibility.
- Full API collection attempted but blocked by missing installed package
  metadata. Pinned dependencies, lint/format/type checks, full frontend suite,
  builds and lab integration are not verified by this review. Prior results in
  the session log are historical, not current CI evidence.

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
