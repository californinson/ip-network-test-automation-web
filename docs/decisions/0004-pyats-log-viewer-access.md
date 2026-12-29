# 0004: pyATS log viewer access

**Status:** Accepted (maintainer-approved beta direction; not implemented)

**Date:** 2026-11-30

## Context

The framework launcher prints `pyats logs view <archive>.zip --host <vm-ip>`.
Per maintainer-supplied description of the pyATS CLI (vendor documentation, not
verified in this repository):

- It starts a temporary HTTP server on the Automation VM that serves one existing
  pyATS archive; it re-executes no testcases and opens no device connections.
- `--host` selects the bind address (the VM IP for remote access, or loopback),
  `--port` optionally fixes the port (otherwise automatically allocated and only
  visible in the command output), and `--no-browser` suppresses a local browser.
- The protocol is plain HTTP with no authentication. Anyone who can reach the
  port can read the whole archive: device commands, outputs, tracebacks and
  possibly secrets. The server lives only while the process runs.
- It shows job, testcase, section and step results, Common Setup/Cleanup,
  timings, device command output and logs.

The maintainer wants this viewer integrated into the web app. This conflicts with
[ADR 0001](0001-repository-and-deployment-boundaries.md) and
[ADR 0002](0002-worker-communication-and-contract-versioning.md) (browsers never
contact the Automation VM; the platform never initiates connections or commands
there) and with the untrusted-content rules in [security.md](../security.md).

## Decision drivers

- Authorize viewer startup for a given execution; full per-user viewer access
  enforcement remains a production requirement.
- Restrict the beta HTTP viewer to approved workstations; unauthenticated
  plaintext viewer access is an acknowledged beta exception, not the target
  production posture.
- The platform never chooses paths, hosts, ports or commands on the VM.
- A running viewer proves nothing about verdict, cleanup or report outcomes.

## Options

1. **Browser connects to the viewer on the VM directly (`--host <vm-ip>`).**
   Accepted for a first beta only, combined with option 3.
2. **Free-form command execution or SSH from the platform.** Rejected following
   the maintainer's clarification: viewer startup uses worker pull, not SSH.
3. **Pull model (selected).** The user clicks "Open logs". The worker
   polls outbound, sees a viewer request for that execution, starts
   `pyats logs view <its own archive> --host 10.245.170.158 --no-browser`, and
   reports the verified viewer URL. For beta, the browser opens that URL directly
   in a new window; no platform tunnel or viewer proxy is required.
4. **Push variant (maintainer-preferred; needs a partial supersession of ADR 0002).**
   The platform sends one fixed request type, "open viewer for execution X",
   to a worker control endpoint on the VM. The endpoint is mutually authenticated
   and firewall-allow-listed to the platform. The viewer binds to loopback; a
   VM-local reverse proxy provides TLS and a one-time, short-lived token. The
   platform returns the proxy URL (or proxies it) after per-user authorization.
   The browser never reaches an unauthenticated viewer. This applies to viewer
   sessions only: all other worker traffic stays worker-initiated.
5. **Download-only sanitized archive.** Users run `pyats logs view` locally on the automation VM.
   Fallback if options 3 or 4 cannot meet the controls below.

## Decision

Integrate the viewer using **worker pull with direct browser access for beta
(options 3 and 1)**, as clarified and accepted by the maintainer on 2026-11-30.
This partially supersedes the browser-to-Automation-VM prohibition in ADRs 0001
and 0002 for the results viewer only. Worker control remains outbound authenticated
HTTPS. Platform SSH, arbitrary commands and the push variant are not authorized.

Provide "Open results" per execution and a general "My results" entry listing
the user's authorized executions. Selecting an execution opens the viewer for
its attempt's archive; the worker supplies the execution/attempt association.
Browse and download archive contents through the native viewer, not a separate
platform file browser. An archive can contain multiple testcases. This decision
does not claim that pyATS combines all of a user's archives in one viewer.

Required controls for the pull model:

- Fixed request type keyed by an existing execution/attempt ID. The worker resolves
  the archive itself; no archive path, host, port or arguments come from the platform.
- The worker binds the viewer to the configured Automation VM interface and
  verifies startup and the actual listening port before reporting availability.
  The backend validates reported URL scheme, configured host and permitted port
  before offering a link; it never exposes an arbitrary worker-supplied URL.
- Authorize the user's execution listing and viewer-start request server-side and audit
  access requests. Direct HTTP viewer access does not inherit platform login:
  anyone with network access to its port may read the archive. Local Platform VM
  accounts do not protect that port. This is an explicitly accepted beta risk,
  not per-user authorization of viewer requests or production security approval.
- Restrict network access to approved beta workstations and configured viewer
  ports. TLS and per-user viewer access enforcement remain production blockers.
- Open the viewer on its separate origin in a new window without an opener;
  never embed its HTML in the application or send application tokens in its URL.
- Short-lived, single-archive sessions with a maximum count; the worker stops the
  process on expiry or close. The port is taken from verified process output.
- Archives are sanitized according to security.md before a viewer is started.
- A security review of the viewer (path handling, content types, active content).
- Viewer availability never feeds lifecycle, verdict, cleanup or report state.

## Consequences

- Users get the familiar pyATS viewer without a custom results UI.
- Beta needs worker-owned viewer process management and a verified URL response,
  not a tunnel or inbound worker control endpoint. Contracts need a viewer
  request/response message (a contract change to be flagged when added).
- The platform shows universal-job execution summaries, not testcase pass/fail.
  Actual testcase verdicts are viewed only in the native pyATS viewer.
- Depends on worker identity and transport decisions (roadmap milestone 2).
- Approving this ADR does not authorize lab execution or production deployment.

## Approval

The maintainer of both repositories accepted this direction on 2026-11-30 and
explicitly selected "Worker pull starts a VM-bound viewer; browser opens its URL
directly for beta" when resolving the amended ADR's contradictory alternatives.
This records product/architecture acceptance, not independent security or
operations approval. No viewer startup, lab action or deployment was performed.
