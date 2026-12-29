# Using Copilot in PyCharm

Open this repository as a PyCharm project. For a new task, point Copilot at
[AGENTS.md](../AGENTS.md), the [current checkpoint](next-steps.md), and the code
or tests that are relevant to the request. If your IDE does not include those
files in context, attach them or paste the relevant sections into the chat.

Give Copilot a concrete outcome and a way to verify it. For example:

> Read AGENTS.md and docs/next-steps.md. Work in the synthetic demo. Add
> coverage for a failed run and verify that it offers no result archive.
> Run the relevant existing checks and report what passed.

For changes to worker messages, attach the specific schema and
[contract documentation](../contracts/README.md). For architectural decisions,
use the [ADR index](decisions/README.md). At handoff, check the diff, update the
checkpoint with current state, and put historical evidence in the
[session log](session-log/README.md).
