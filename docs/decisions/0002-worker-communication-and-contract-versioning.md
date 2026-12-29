# 0002: Worker communication and contract versioning

**Status:** Accepted (communication direction and policy; message shape is a candidate)

**Date:** 2026-11-19

**Partially superseded:** [ADR 0004](0004-pyats-log-viewer-access.md) permits
direct browser access to the worker-started pyATS viewer for beta only.
Worker control remains worker-initiated; platform SSH remains prohibited.

## Context

The Automation VM owns privileged lab access and the framework releases
independently of the platform. Lost connections, duplicate delivery and
ambiguous process outcomes must not cause duplicate disruptive lab actions.
The framework's universal-job `EXECUTED` summary does not establish a test pass.

## Decision

Workers initiate authenticated HTTPS connections to claim work, renew ownership,
report progress and upload artifacts. The platform does not SSH to the Automation
VM and browsers do not contact it.

Use explicitly versioned JSON Schema Draft 2020-12 messages. Negotiate a mutually
supported exact contract version independently of platform/framework release
numbers. Reject incompatible work before lab actions; never silently downgrade
or infer compatibility from matching major package versions.

Keep platform execution, attempt and correlation IDs distinct from testcase and
TestRail identities. Keep lifecycle, actual verdict, cleanup, report generation
and publishing separate. Delivery may be duplicated; do not promise exactly-once
execution. Lease expiry is uncertainty, not permission to relaunch or release lab
resources. Cancellation request, confirmed termination and verified cleanup are
different facts.

The [contract documentation](../../contracts/README.md) defines the current
candidate semantics and change policy. **Contract 1.0 is unverified**; this ADR
does not approve its implementation-specific field mappings.

## Alternatives

Platform-initiated SSH or browser access would cross the lab trust boundary.
Unversioned messages or lockstep repository releases would make upgrades fragile.
Treating a process exit/`EXECUTED` as PASSED would misrepresent test evidence.
Automatic retry on lease expiry could run two disruptive actions concurrently.
These alternatives are rejected.

## Consequences

The future platform needs durable claims/events, deduplication, authorization,
reservations and operator recovery. The future worker needs a durable execution
journal and framework-specific evidence for verdict and restoration.

Polling versus another worker-initiated transport, worker authentication
mechanism, lease duration/renewal, fencing, claim/ack API, cancellation delivery,
upload protocol and verdict mapping remain **proposed or undecided**. No worker
HTTP route or authentication exists in this increment.
