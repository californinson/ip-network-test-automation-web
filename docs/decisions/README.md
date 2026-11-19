# Architecture decision records

| ADR | Status | Scope |
| --- | --- | --- |
| [0001](0001-repository-and-deployment-boundaries.md) | Accepted | Two repositories, two VMs, ownership boundaries |
| [0002](0002-worker-communication-and-contract-versioning.md) | Accepted | Worker-initiated communication and independent, versioned releases |
| [0003](0003-initial-technology-stack.md) | Accepted | Initial technology stack and intentionally limited foundation |

**Accepted does not mean implemented.** Each ADR distinguishes accepted
architecture from proposed details. In particular, accepting versioned contracts
does not validate the current 1.0 message candidate against a worker.

Add a sequential `NNNN-short-title.md` for a meaningful new decision. Include
status (`Proposed`, `Accepted`, `Rejected`, `Superseded`), date, context, decision,
alternatives, and consequences. Identify owners/approval evidence when an
organizational or cross-repository decision is required. Start unsettled choices
as Proposed; do not turn an implementation convenience into accepted architecture.

Use a new ADR to supersede an accepted decision; link the replacement from both
records, preserve historical rationale, and update the architecture, security,
contract documentation and tests affected. Breaking contract changes require an
explicit compatibility/migration statement and review by both repositories.
