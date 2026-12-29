# Project checkpoint

## What works today

The local web demo runs one synthetic Route lookup testcase. The browser polls
its status and can preview the ZIP’s report or download the ZIP. Results are
stored in memory until backend restart. Liveness and version endpoints report
the local API’s status and the unverified worker contract.

The platform has candidate worker schemas and offline tests for message shape,
viewer URL and assignment checks, and synthetic runtime-input authorization,
digest verification and isolated materialization. The real worker transport,
persistence, authentication, and pyATS viewer remain pending.

## What to do next

| Where | Next deliverable |
| --- | --- |
| **Web app repository** | Keep the local demo runnable. Use the existing candidate shapes when jointly checking the first worker result. |
| **Automation framework repository** | On a pinned revision, build and test a synthetic adapter for one approved testcase. Verify exact catalogue selection, immutable non-secret inputs, a private attempt directory, and a final ZIP receipt with attempt ID, byte size and checksum. |
| **Both repositories** | Verify a successful attempt, two concurrent attempts, and a forced archive-generation failure. Record both commit IDs and the test evidence before claiming compatibility. |

The agreed framework comparison baseline is main
`03a847451c1e0ffc7a9c6a04a842392183b6d0d9` (7.4.0). The later Copilot report
described workspace files near `3d5106b8`. Its Git status and differences from
the baseline were unverified. Confirm the tested framework revision and
catalogue generator before using that report as release evidence.
[Contract review](../contracts/contract-framework-review-2026-11-19.md)

Framework-side traffic-generator requirement metadata and worker-local
credential resolution remain open. Beta archive viewing still depends on
[ADR 0005 controls](decisions/0005-accepted-risk-beta-lab-viewer.md). See the
[roadmap](roadmap.md) for later platform milestones and the
[ADR index](decisions/README.md) for open decisions.

## Verification

- 2026-12-30 repository reorganization: local CI passed with 204 backend tests,
  12 frontend tests, lint, type checks and builds. Checked 96 local link
  targets in the active Markdown guides.
- 2026-12-29 demo: local CI passed with 204 backend tests and 12 frontend tests.
  Browser verification completed a run and opened the report. The resulting ZIP
  contained the same report and the matching run ID.
- Earlier evidence and decisions are recorded in the
  [session log](session-log/README.md).
