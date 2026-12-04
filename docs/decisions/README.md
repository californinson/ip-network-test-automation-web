# Architecture decision records

| ADR | Status | Scope |
| --- | --- | --- |
| [0001](0001-repository-and-deployment-boundaries.md) | Accepted | Two repositories, two VMs, ownership boundaries |
| [0002](0002-worker-communication-and-contract-versioning.md) | Accepted | Worker-initiated communication and independent, versioned releases |
| [0003](0003-initial-technology-stack.md) | Accepted | Initial technology stack and intentionally limited foundation |
| [0004](0004-pyats-log-viewer-access.md) | Accepted (beta) | Worker-pull viewer startup and direct browser access; partial supersession of 0001/0002 |
| [0005](0005-accepted-risk-beta-lab-viewer.md) | Accepted (beta risk) | Accepted security risk for the beta viewer, with controls, review and expiry dates |
| [0006](0006-user-credential-provisioning.md) | Proposed | Settings-based worker-pulled credential provisioning with user isolation |
| [0007](0007-runtime-input-snapshots.md) | Accepted (implementation deferred) | Immutable runtime-input snapshots and worker-local credentials |

**Accepted does not mean implemented.** Each ADR distinguishes accepted
architecture from proposed details. In particular, accepting versioned contracts
does not validate the current 1.0 message candidate against a worker.

Read the [active checkpoint](../next-steps.md) for the next decision and use
[the ADR workflow](../../.github/prompts/create-adr.prompt.md) to draft proposals.

Add a sequential `NNNN-short-title.md` for a meaningful new decision. Include
status (`Proposed`, `Accepted`, `Rejected`, `Superseded`), date, context, decision,
alternatives, and consequences. Identify owners/approval evidence when an
organizational or cross-repository decision is required. Start unsettled choices
as Proposed; do not turn an implementation convenience into accepted architecture.

Use a new ADR to supersede an accepted decision; link the replacement from both
records, preserve historical rationale, and update the architecture, security,
contract documentation and tests affected. Breaking contract changes require an
explicit compatibility/migration statement and review by both repositories.
