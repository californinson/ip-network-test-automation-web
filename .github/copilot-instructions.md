# Contributor instructions

- Work only in this repository. Preserve existing work and local IDE files.
  Never stage `.idea/`, secrets, generated testbeds, or local environment files.
- Read the relevant [architecture](../docs/architecture.md),
  [security requirements](../docs/security.md), [ADRs](../docs/decisions/README.md),
  and [contracts](../contracts/README.md) before changing behavior.
- This repository owns the Platform VM control plane. The worker, pyATS,
  vendor tests, device credentials, and lab access belong in
  `sky-uk/gnsp-ip-network-test-automation` on the Automation VM. Do not copy or
  implement them here; do not use browser-to-lab connections or platform SSH.
- Keep implemented capabilities distinct from plans. Do not add fake results,
  success-returning placeholders, or liveness claims about database/lab readiness.
- Keep Python/frontend dependencies and generated lockfiles separate. Use the
  exact checks in [development.md](../docs/development.md); update documentation
  and tests with behavior changes, and record unresolved choices as proposals.
- Flag breaking contract changes explicitly, update synthetic positive/negative
  fixtures, and preserve offline `$ref` resolution. Platform and framework
  releases are independent; candidate schemas are not verified compatibility.
- Never infer PASSED from EXECUTED, process completion, or an exit code. Keep
  lifecycle, verdict, cleanup, and report/publishing outcomes separate.
- Never automatically retry potentially active lab work or free reservations
  on lease expiry. Cancellation requests do not prove termination or cleanup.
- Never put credentials, tokens, or credential-bearing testbeds into messages,
  fixtures, browser responses, logs, or artifacts. Use approved testcase and
  input references, never arbitrary scripts, commands, or filesystem paths.
- Mock/offline tests do not establish lab integration or production readiness.
  Authentication and authorization remain production blockers.
