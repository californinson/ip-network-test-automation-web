# Feature: pyATS results viewer (beta)

**Status:** Feature requirement recorded; candidate schemas and pure validation
helpers exist. No viewer API, frontend flow or worker integration is implemented.
**Decisions:** [ADR 0004](../decisions/0004-pyats-log-viewer-access.md) (design),
[ADR 0005](../decisions/0005-accepted-risk-beta-lab-viewer.md) (accepted risk and controls).
**Roadmap:** Milestone 5, "Authorized artifact access" and "Results and log viewing".
Depends on worker identity and transport (milestone 2) and on the worker
implementation in the framework repository (milestone 4).

This note describes how the feature should be built once its dependencies are in
place. It is an implementation plan, not a description of existing behaviour.

## Goals and ownership

**Goal 1 — exact archive association (framework repository, prerequisite):**
the framework records which final pyATS archive belongs to each execution and
attempt. The association must not depend on choosing the newest archive.

**Goal 2 — open the associated archive in the viewer (web-app requirement,
deferred):** when an authorized user selects **Open results**, the platform
creates a worker-pulled request for that execution, attempt and archive reference.
The framework-owned adapter resolves the exact archive, starts `pyats logs view`,
verifies that it is ready, reports its URL/status, and manages viewer expiry.
The platform validates and presents the resulting URL; the browser opens it in a
new window.

Goal 2 does not start or retry testcases, identify an archive by recency, or
interpret testcase verdicts. Viewer lifecycle remains independent of execution,
cleanup and report state. The local adapter and archive handling belong in the
framework repository; this web app owns the future authorized request/listing
flow and response validation. Goal 2 is deliberately deferred until the platform
has the required authentication, persistence and worker-transport foundations.
The candidate messages and pure validators are design/test artifacts only and do
not implement that flow.

## What the feature does

- A user opens an execution and selects **Open results**, or uses **My results**
  to see all executions they are authorised to view.
- The platform authorises the request and asks the worker to start a viewer for
  that execution's attempt archive.
- The worker starts `pyats logs view` on the Automation VM, bound to its configured
  interface, and reports the verified URL.
- The browser opens that URL in a new window, without an opener, on its own origin.
- The worker stops the viewer on expiry or an explicit close request; browser tab
  closure alone is not proof of termination.

## What does not change

- The platform never chooses an archive path, host, port, or command. The worker
  resolves the archive from the execution and attempt IDs.
- The platform never connects to the Automation VM over SSH.
- Application tokens never go into the viewer URL, and viewer HTML is never embedded
  in the application.
- The platform displays execution summaries (`EXECUTED` or `ERROR`), not pass or
  fail verdicts. Verdicts appear only in the native pyATS viewer.

## Responsibilities

| Component | Responsibility |
| --- | --- |
| Platform API (this repo) | Authorise listing and start requests, record audit events, validate the reported URL, return a link only when it passes validation |
| Platform frontend (this repo) | "Open results" and "My results" entry points, loading and error states, open the viewer in a new window |
| Worker (framework repo) | Receive a fixed request keyed by execution and attempt ID, locate the archive itself, start and stop the viewer, verify the listening port, report the URL |
| Owner (both repos) | Palo Alto policy, network rules for workstation access, archive handling for the beta |

## Flow

1. User clicks **Open results** on an execution they can see.
2. `POST` to the platform creates a viewer request record with status `requested`.
   The request is authorised against the execution, and an audit event is written.
3. The worker, which polls outbound over authenticated HTTPS, claims the viewer request.
4. The worker starts the viewer and checks that the process is listening on the
   expected interface and port.
5. The worker reports `ready` with the verified URL, or `failed` with a short reason.
6. The platform validates the reported URL (see below) and marks the request `ready`
   with an expiry time.
7. The frontend opens the URL in a new window.
8. On expiry or close, the worker stops the viewer and reports `stopped`.

Viewer status is kept separate from execution lifecycle, verdict, cleanup, and
report state. A failed viewer never changes an execution's result.

## URL validation (platform side)

Before offering a link, the backend must check that the reported URL:

- uses `http` for the beta (or `https` once TLS exists),
- has a host equal to the configured Automation VM address (from configuration, not
  from the worker message),
- has a port within the configured viewer port range,
- has a path that the backend does not interpret, and
- is not returned to any client other than the authorised user who requested it.

The backend never exposes an arbitrary worker-supplied URL.

## Session limits (proposed values, owner to confirm)

| Setting | Proposed value | Notes |
| --- | --- | --- |
| Viewer lifetime | 30 minutes | Worker stops the process at expiry |
| Concurrent viewers per user | 2 | Enforced by the platform when requesting |
| Concurrent viewers per Automation VM | 5 | Enforced by the worker |
| Viewer port range | Owner to configure | Must be allowed by the firewall rules in ADR 0005 |

These are proposals. The owner sets the final values in configuration.

## Contract changes

The original contract 1.0 candidate lacked viewer messages. The current
expanded candidate includes the following messages, subject to joint review
and compatibility evidence:

- `viewer-request`: request ID, execution ID, attempt ID, correlation ID, archive
  reference, creation time and session deadline.
  It contains no paths, hosts, ports, or arguments.
- `viewer-status`: request/event IDs, execution context, archive reference,
  sequence, state, verified URL and deadline (when ready), fixed error code
  (when failed), worker identity and observation time.

Candidate `archive-association`, `viewer-request` and `viewer-status` schemas
now exist under `contracts/v1/` with synthetic fixtures and offline tests.
The status schema supports `starting`, `ready`, `failed`, `expired` and `stopped`;
failed messages use fixed error codes rather than raw process output.
`backend/src/network_test_platform/viewer.py` validates root URLs against an
explicit scheme/host/port policy. The tests reject wrong hosts/ports and malformed
links. These checks are not wired into an endpoint; association authorization,
live session expiry enforcement, durable delivery and framework-side evidence
remain unimplemented.
See the contract README for compatibility limitations.

The pure `validate_ready_viewer` check binds a ready snapshot to a trusted
request/worker/archive assignment and checks observation time and session expiry
before applying URL policy. This is offline validation only. Production callers
still need authorization, durable current-state selection, replay protection
and deadline enforcement throughout the session.

## Data and audit

- Viewer request records: request ID, execution ID, attempt ID, requesting user,
  status, created, ready, and expired times, and the validated URL.
- Audit events: request created, request authorised or denied, viewer ready or failed,
  viewer stopped or expired, and each access to a viewer URL where the platform can observe it.
- Never store tokens, archive contents, or device output in these records.

## API (planned)

| Route | Purpose |
| --- | --- |
| `GET /api/executions` | List executions the user may see, including the viewer entry point |
| `POST /api/executions/{id}/viewer` | Request a viewer for the execution's attempt |
| `GET /api/viewer-requests/{id}` | Poll the request status and, when ready, the validated URL |

Only implemented routes appear in OpenAPI. Add these routes only when their
handlers, authorisation checks, and tests exist.

## Frontend (planned)

- **Open results** on an execution: a button that starts a request, shows
  "Starting viewer..." while polling, then opens the URL in a new window with
  `noopener`.
- **Failure states:** an explicit message for denied, failed, and timed-out requests.
  Never show a fake success.
- **Warning:** a short note that the beta viewer is not authenticated, and that the
  user should only use it on lab data.

## Tests to write

- Backend: authorisation denied for an execution the user cannot see; URL validation
  rejects a wrong host, a wrong port, and a non-HTTP scheme; expired requests are
  not returned as ready.
- Contract: the fixtures listed above.
- Frontend: pending, ready, failed, and timed-out states; the window opens with
  `noopener` and no tokens in the URL.
- Worker (framework repo): starts only for a valid execution and attempt, reports the
  real listening port, stops on expiry, and enforces the concurrency limits.

## Open items

- Owner to confirm the workstation access rule (ADR 0005, control C2).
- Owner to confirm the session limits and the viewer port range.
- Worker identity and transport must be decided before the worker side can authenticate
  its viewer-status messages (roadmap milestone 2).
- Contract messages for the viewer need to be agreed with the framework maintainers.
- Archive sanitisation is not in place for the beta (accepted in ADR 0005, control
  exit criterion 3).
- Goal 1 exact archive association is a framework prerequisite. Goal 2 viewer
  startup/status/session management is a deferred framework adapter requirement
  consumed by this web app; neither is implemented by this feature note.
