# 0005: Accepted risk for the beta lab results viewer

**Status:** Accepted (risk acceptance, beta only)

**Date:** 2026-12-01

**Owner and approver:** Repository owner of both `ip-network-test-automation-web` and
`sky-uk/gnsp-ip-network-test-automation`. Approval evidence reference: `[to be filled in]`

**Related:** [ADR 0004](0004-pyats-log-viewer-access.md) (viewer design),
[security requirements](../security.md) (production blockers),
[viewer implementation notes](../features/pyats-log-viewer.md)

## Context

ADR 0004 accepts that the beta results viewer is a `pyats logs view` HTTP server
started by the worker on the Automation VM and opened directly by the browser.
The viewer uses plain HTTP and has no authentication. Anyone who can reach its
port can read the whole archive, including device commands, outputs, tracebacks,
and any secrets that the archive happens to contain.

The owner has decided to accept this risk for the beta. Both VMs sit in a lab
environment, and the network controls below limit who can reach them.

## Decision

The owner accepts the risks listed in this record for the **beta lab results
viewer only**, on the conditions below. This acceptance does not cover production,
does not cover real customer or production data, and does not authorise any
other feature.

## Network assumptions (owner-provided)

- **Intra-VM communication is trusted.** Connections between the Platform VM and
  the Automation VM may use any ports and protocols required by the application.
- **Device access is controlled by a Palo Alto firewall.** All traffic from the
  Automation VM to lab network devices and traffic generators is permitted or
  denied by that firewall, not by the VMs themselves.
- **Lab environment.** Both VMs run in a lab environment that the owner considers
  safe for this work.

## Accepted risks

1. **Unauthenticated viewer.** The pyATS viewer has no login. Anyone who can
   reach its port can read the archive.
2. **Plain HTTP.** Viewer traffic is not encrypted. Archive contents can be read
   by anyone with network visibility on the path.
3. **Unsanitised archive content.** Archives may contain device command output,
   tracebacks, and secrets. ADR 0004 requires sanitisation before the viewer is
   started. The owner accepts that this control is **not in place for the beta**.
4. **No per-user viewer authorisation.** The platform authorises the viewer start
   request, but the viewer port does not check the user.
5. **Platform login not inherited.** Local platform accounts, if they exist, do not
   protect the viewer port.

## Controls in place or required for the beta

These are conditions of the acceptance. Each one must be true before the viewer
is used with lab data.

- **C1. Palo Alto policy.** Only the Automation VM may reach lab devices and traffic
  generators, and only on the ports the framework needs. Owner-maintained.
- **C2. Workstation access.** The viewer port and the Platform VM port (5173 in the
  test setup) are reachable only from named beta workstations. `[Owner to confirm
  the exact rule and where it is enforced.]`
- **C3. No production credentials or data.** Lab use only. No production credentials,
  customer data, or production device configuration in lab archives.
- **C4. No credentials in the platform.** Device and traffic-generator credentials
  stay on the Automation VM, as ADR 0001 requires.
- **C5. Viewer lifetime.** Viewer sessions end after a bounded time and a maximum
  number of concurrent sessions, as described in the implementation notes. The
  values are proposed and must be set by the owner.
- **C6. Audit.** Viewer start requests and their outcomes are recorded with the
  requesting user, execution ID, attempt ID, and time, without storing tokens or
  archive contents.
- **C7. Viewer is not a result.** Viewer availability never changes execution
  lifecycle, verdict, cleanup, or report state (ADR 0004).

## Review and expiry

- **Review date:** 2027-03-01
- **Expiry:** 2027-06-01. After this date the acceptance lapses unless renewed
  in a new record.
- The acceptance is also reviewed whenever the viewer's network path, the
  archive contents, or the lab scope changes.

## Exit criteria

This risk is closed when all of the following are true:

1. Corporate OIDC/SSO is integrated and the platform authorises viewer access per user.
2. The viewer is served over authenticated HTTPS, or the viewer is replaced by a
   sanitised download-only archive model (ADR 0004 option 5).
3. Archives are sanitised before the viewer can be started, with evidence.
4. A security review of the viewer (path handling, content types, active content)
   is recorded.
5. This record is superseded by a new ADR or marked Closed with evidence.

## Consequences

- The beta may be used for lab testing with lab data only.
- The owner accepts responsibility for the controls above.
- Production deployment remains blocked until the exit criteria are met.
- Other security blockers in [security.md](../security.md) remain open.

## Approval record

| Field | Value |
| --- | --- |
| Accepted by | Repository owner (name and role: `[to be filled in]`) |
| Date | 2026-12-01 |
| Evidence reference | `[ticket, email, or meeting note]` |
| Next review | 2027-03-01 |
| Expiry | 2027-06-01 |

This record accepts risk. It does not approve independent security testing,
production deployment, or changes to the Palo Alto policy.
