# Network Test Automation Web Platform — repository instructions

## Start and finish each development session

- Read `docs/next-steps.md` first. Inspect the current branch, `git status --short`,
  staged/unstaged changes and relevant implementation. Do not assume that a
  previous chat, a linked file or a checkpoint is complete or current.
- Read the applicable documents below before planning or editing. If a required
  file is unavailable, ask for it; if the checkpoint, code and decisions conflict,
  identify the conflict and obtain owner direction before changing behaviour.
- Work on the agreed objective only. Propose a plan before substantial changes;
  do not implement a different milestone or accept an ADR without owner approval.
- Preserve staged, unstaged and untracked work, including local IDE configuration.
  Never automatically commit, stage, stash, reset, push, deploy or touch another
  repository. Ask before destructive operations or external calls.
- At handoff, update `docs/next-steps.md` and append a dated entry to the monthly
  `docs/session-log/` file. Record actual tests, limitations, decisions, pending
  approvals, and next actions. Do not report a proposed action as completed.

## Context map — read relevant files explicitly

| File | Authority |
| --- | --- |
| `docs/next-steps.md` | Current work, blockers, next action; verify against code/Git |
| `docs/architecture.md` | Component ownership and deployment boundaries |
| `docs/decisions/README.md` and applicable ADRs | Accepted decisions, exceptions and unresolved proposals |
| `docs/security.md` | Security requirements and production gates |
| `docs/roadmap.md` | Milestone sequencing and acceptance evidence |
| `contracts/README.md`, `contracts/v1/`, `tests/contract/` | Candidate message semantics and offline checks |
| `contracts/contract-framework-review-2026-11-19.md` | Historical framework comparison and compatibility gaps |
| `docs/features/pyats-log-viewer.md` | Viewer requirements, ownership and deferred implementation |
| `docs/development.md`, `.github/workflows/ci.yml` | Supported tools and verification commands |
| `docs/copilot-workflow.md` | Prompt usage, context management and handoff |

Accepted ADRs govern decisions; actual source/tests establish implementation
status. Proposed ADRs, roadmap items and historical log entries do not grant
implementation authority. Raise conflicts; do not silently resolve them.

## Scope and non-negotiable boundaries

- This repository owns the React/TypeScript frontend, FastAPI control plane and
  future PostgreSQL persistence, scheduling and authorization on the Platform VM.
  The separate `sky-uk/gnsp-ip-network-test-automation` repository owns pyATS,
  worker adapter, testcases, device access, testbeds and archive lifecycle on the
  Automation VM. Treat its source as read-only reference when supplied. Do not
  modify, copy or implement its code in this repository.
- Worker communication is worker-initiated and authenticated by design; no
  platform SSH, arbitrary script execution or browser-to-device access. The sole
  planned beta browser-to-worker exception is the direct viewer in ADR 0004,
  constrained by ADR 0005. Do not generalize that exception.
- Keep credentials, tokens and credential-bearing testbeds out of prompts,
  fixtures, browser responses, logs and artifacts. No credential collection:
  ADR 0006 is Proposed and does not supersede existing restrictions.
- ADR 0005 is beta lab-only, conditional on C1–C7; review 2027-03-01, expiry
  2027-06-01 unless renewed in a new record. Do not assume C2/C5 are satisfied or
  fill approval evidence without owner confirmation. Production remains blocked.
- Never infer PASSED from EXECUTED, process completion or exit code. Keep
  lifecycle, verdict, cleanup, reporting and viewer status independent. The
  planned platform display uses execution summaries, not testcase verdicts.
- Never automatically retry potentially active lab work or release reservations
  on lease expiry. Cancellation is not evidence of termination or cleanup.
- Use approved testcase and input references, never arbitrary paths or commands.
  Exact execution/attempt archive association is a framework prerequisite; do
  not select the newest archive. Viewer UI/API and worker transport are deferred.
- No fake results, success placeholders, invented infrastructure, readiness
  claims or live lab actions. Liveness is process-only. Mock/offline tests do
  not establish integration, security-control compliance or production readiness.

## Implementation and verification

- Keep Python 3.12/uv and Node 24/npm dependencies and lockfiles separate. Use
  `docs/development.md` for exact commands and the CI matrix. Follow current
  conventions and keep frontend requests relative to `/api`; use explicit error,
  loading and timeout states. Never expose secrets through `VITE_*` variables.
- Keep contracts on Draft 2020-12, with versioned IDs and offline `$ref`
  resolution. Flag candidate wire changes and breaking changes explicitly;
  published versions are immutable. Update synthetic positive/negative cases,
  mappings and relevant docs. Do not claim compatibility without evidence from
  both exact repository revisions; releases are independent.
- Update tests and docs with behaviour changes. Use focused tests first and the
  relevant full CI checks before handoff. Report command, result, environment
  mismatch and unexecuted checks; never invent pass counts or modify tests just
  to hide failures. Do not install dependencies or contact company services
  without appropriate approval.
- Do not stage or include `.idea/`, caches, generated testbeds, secrets or local
  environment files. Keep the change minimal and inspect the final diff.
