# GitHub Copilot in PyCharm — development workflow

This repository is the persistent context. The workflow does not depend on
native Copilot Memory, cross-chat history or a particular model. It applies to
web-platform work only; the framework is a read-only external dependency.

## 1. Configure and verify once

1. Open the web repository root as a PyCharm project, with `.github/` visible.
2. In **Settings → Tools → GitHub Copilot → Customizations**, check that workspace
   repository instructions are enabled, if your installed plugin exposes this
   control. The repository instruction file is `.github/copilot-instructions.md`.
3. Start a new chat and ask Copilot which instructions it used and what the
   current milestone and platform/framework boundaries are. Check the response's
   references (if available), explicitly attach the checkpoint if needed, and
   compare the answer with the repository. A plausible answer alone is not proof
   that instructions were automatically loaded.
4. Type `/` in Chat and look for `resume-session`. Reusable prompt files are
   `.github/prompts/*.prompt.md`; exact picker and availability may depend on
   plugin version, selected mode and enterprise policy. If unavailable, open the
   Markdown prompt and paste its body into Chat, attaching the named files.
5. If the installed plugin supports global project context, optionally add
   `.github/copilot-instructions.md`, `docs/next-steps.md` and the ADR index.
   Add architecture/security/contract files per task rather than loading all
   documents or historical logs by default. Verify references after any change.

No external memory service, plugin installation, personal account or enterprise
policy change is required. This repository does not change PyCharm settings or
corporate Copilot controls. Verify availability in your actual IDE.

Official reference: [GitHub Copilot documentation](https://docs.github.com/en/copilot).

## 2. Everyday loop

| Step | Action | Expected outcome |
| --- | --- | --- |
| Resume | New chat, `/resume-session` | Read-only context brief and proposed objective |
| Scope | Supply the specific objective/acceptance criteria | Confirm plan and decisions before substantial edits |
| Implement | Select a prompt below and attach task-specific files | Focused changes within the approved milestone |
| Verify | Review diff; run documented focused and CI checks | Actual results, limitations and outstanding issues |
| Close | `/close-session`; inspect the documentation diff | Current checkpoint and dated historical entry |
| Continue | Reopen the same chat for the same small task, or start fresh | Context reconstructed from repository, not chat recollection |

Use Ask/read-only mode for discovery and review where available, and Agent/edit
mode only for approved changes. Never rely on the mode itself to enforce safety.
Use one chat per coherent implementation stage; change chats when switching
between unrelated work, when references are lost or the context becomes noisy.
Close the old session first. There is no assumed universal attachment limit;
attach files explicitly using the IDE picker or drag/drop where available, and
check that the response actually uses them. Do not attach `.env`, credentials,
full logs, testbeds or the whole framework archive.

## 3. Prompt catalogue

| Prompt | Use |
| --- | --- |
| [/resume-session](../.github/prompts/resume-session.prompt.md) | Reconstruct current state; no edits |
| [/add-feature](../.github/prompts/add-feature.prompt.md) | Approved feature scope, implementation and acceptance tests |
| [/create-adr](../.github/prompts/create-adr.prompt.md) | Draft a Proposed ADR, preserve approval gate |
| [/contract-change](../.github/prompts/contract-change.prompt.md) | Candidate message change, compatibility and synthetic evidence |
| [/bug-fix](../.github/prompts/bug-fix.prompt.md) | Reproduction, root cause and minimal regression fix |
| [/tests](../.github/prompts/tests.prompt.md) | Focused offline test coverage |
| [/refactor](../.github/prompts/refactor.prompt.md) | Behavior-preserving restructuring |
| [/docs](../.github/prompts/docs.prompt.md) | Reconcile docs against implementation |
| [/review](../.github/prompts/review.prompt.md) | Read-only evidence-based review |
| [/close-session](../.github/prompts/close-session.prompt.md) | Update checkpoint and historical log |

Example: after `/resume-session`, request `/contract-change` with the specific
archive-association constraint and synthetic fixture. Attach the relevant schema,
contract semantics, historical review and test file. Require a proposed plan and
compatibility note before approving edits. Do not request viewer API/UI work
while milestone 1 remains open.

## 4. Context ownership

- Standing instructions: `.github/copilot-instructions.md` — enduring rules,
  not a copy of the active feature or full chat history.
- Active state: [next-steps.md](next-steps.md) — current stage, exact revisions,
  blockers, next actions and actual validation. Keep it concise; replace stale
  state and archive history rather than appending indefinitely.
- Decisions: [ADR index](decisions/README.md) — accepted decisions and proposals;
  do not convert a conversation into approval without evidence.
- Domain authority: [architecture](architecture.md), [security](security.md),
  [roadmap](roadmap.md), [contracts](../contracts/README.md), feature notes and
  [development](development.md). Implementation and tests establish reality.
- Historical context: [session logs](session-log/README.md). Read only relevant
  entries. They do not replace current state or accepted ADRs.

## 5. Acceptance test for context continuity

After completing a session, inspect the checkpoint and log diff, then start a
fresh chat (without a conversation transcript). Run `/resume-session`, attaching
its referenced files explicitly if necessary. Confirm that Copilot identifies
all of the following without inventing facts:

- exact current branch/HEAD and existing local changes;
- milestone 1, candidate contract 1.0 and unverified compatibility;
- actual implemented routes and offline viewer helpers; no operational viewer;
- framework ownership of archive association, with no framework edits;
- ADR 0005 conditions/expiry and ADR 0006 Proposed status;
- real verification evidence and the next approved action;
- no automatic code changes, Git mutation or lab activity.

If it misses a fact, attach the relevant file and verify again; improve the
checkpoint or prompt only when the underlying documentation is actually unclear.
This local acceptance test is required because the supplied archive cannot
establish which corporate Copilot features are enabled.
