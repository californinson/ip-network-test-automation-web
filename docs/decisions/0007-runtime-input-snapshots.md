# 0007: Runtime input snapshots and worker-local credentials

**Status:** Accepted (architecture decision; implementation deferred)

**Date:** 2026-12-04

**Related:** [ADR 0001](0001-repository-and-deployment-boundaries.md)
(repository and credential boundaries), [ADR 0002](0002-worker-communication-and-contract-versioning.md)
(worker-initiated communication and versioned messages), [ADR 0006](0006-user-credential-provisioning.md)
(proposed user credential provisioning)

## Context

The candidate execution job has `runtime_inputs.inventory_ref` and
`runtime_inputs.parameter_set_ref`, and `reproducibility.parameter_set_sha256`.
Their identity, resolution, mutability, and relationship to supplied files were
not defined. The agreed user experience lets an authorized engineer fill or
paste `params.yaml` and, where applicable, `trafficgen.yaml` and `ai_params.yaml`.

The agreed framework baseline is `03a847451c1e0ffc7a9c6a04a842392183b6d0d9`
(7.4.0). The supplied framework checkout was at
`6fd05a9563d2a7e9abc301906a3129f810af67d6`; the reviewed execution and input
files were unchanged from the baseline. Its `universal_job.py` requires
`--params_file`, treats `--trafficgen_file` as optional and injects only cases
present in that file, and loads AI defaults only when an explicit or discovered
`ai_params.yaml` exists. `manage_params_file.py` uses strict YAML parsing and
rejects empty documents and duplicate explicit keys. `ai_params_file.py` allows
global defaults and rejects per-case and per-run blocks.

The framework's testbed builder composes credential-free inventory with
Automation-VM-local credentials. However, traffic-generator provider examples
and configuration schemas include usernames, passwords, and API keys in
`trafficgen.yaml`; no worker-local traffic-generator secret-reference mechanism
was established in the reviewed source. The supplied docs are examples, not
proof that a safe resolution mechanism exists.

## Decision

### Immutable references and manifest

- `parameter_set_ref` identifies one immutable, authorized runtime-input
  snapshot. It resolves to a versioned manifest and fixed-name files only:
  required `params.yaml`, optional `trafficgen.yaml`, and optional
  `ai_params.yaml`. A reference is an identifier, not a bearer capability;
  each resolution requires authorization. Changing any input creates a new
  snapshot; an existing reference is never retargeted.
- The manifest records its version and, for each allowed filename, presence or
  absence, byte length, and SHA-256 of present file bytes. Optional absence is
  explicit and is not represented by an empty file. `parameter_set_sha256` is
  SHA-256 of the manifest's RFC 8785 canonical JSON encoding. The worker verifies
  that digest and every present file digest before parsing or execution.
- `inventory_ref` identifies an immutable, authorized, credential-free
  inventory snapshot. It is not a path, credentials file, or generated
  credential-bearing pyATS testbed. The worker resolves it through a trusted
  local registry that binds the reference to the inventory digest, verifies the
  content, then combines it with existing worker-local credentials using the
  framework's testbed-building flow.

### File presence and content semantics

- `params.yaml` is required. Platform-created single-selection jobs use the
  framework's `case` form with exactly the selected testcase; they do not use
  `run_id`, whose framework meaning is an external TestRail test run. Required
  testcase parameter names are checked against the selected catalogue entry.
  Value/type validation remains testcase/framework-owned. Script/path overrides
  are rejected.
- A missing `trafficgen.yaml` means no traffic-generator configuration is
  injected. A present file must contain a valid top-level `cases` mapping; a
  `cases: {}` mapping, or a testcase absent from `cases`, means no case receives
  traffic-generator configuration, matching the framework's no-injection
  behavior.
  Current catalogue metadata does not establish whether traffic-generator
  configuration is required for a testcase, so platform enforcement of that
  requirement and compatibility claims are blocked until the metadata and
  behavior are jointly defined and synthetically tested.
- A missing `ai_params.yaml` means no AI defaults are supplied. A present file
  must be a mapping containing supported global defaults only; `case` and
  `run_id` blocks are invalid. An empty mapping is distinct from absence and
  supplies no defaults.
- All present files must be non-empty valid UTF-8 YAML mappings. Reject empty or
  null documents, duplicate explicit keys, malformed YAML, unexpected top-level
  shapes, unsupported structures, and resource-limit violations before dispatch.
  The worker passes explicit file paths and uses a private working directory so
  framework default-file discovery cannot change the manifest's meaning.
- YAML values are not authorization to access arbitrary paths, commands, or
  network endpoints. Accept only fields and targets allowed by the selected
  testcase/provider policy; reject unapproved script/path/endpoint overrides
  before execution.

### Credential separation and validation

Network-device credentials remain in the existing worker-local credentials and
testbed model. TestRail credentials remain worker-local and are never included in
platform-managed runtime inputs. Traffic-generator credentials must also remain
outside snapshots. Current provider input examples include inline credentials
and the reviewed source does not establish a worker-local secret mapping;
therefore such configurations are unsupported until the framework owner defines
and synthetically verifies a safe resolution mechanism. Do not silently strip
credential fields and report a successful run.

Use safe YAML loading, reject duplicate keys and validate supported structures.
Explicitly exclude credential values in schemas and provider mappings; parsing
or generic secret scanning alone cannot prove content is credential-free.
Bind the validated snapshot to the authorized execution and attempt, selected
testcase, and catalogue revision. Keep references non-secret and enforce
authorization independently of identifier format.

ADR 0006 remains **Proposed**. This decision does not authorize credential
collection or provisioning, alter that proposal, or supersede the existing
credential boundary in ADR 0001.

### Worker verification, isolation, and failures

The worker verifies authorization and snapshot/inventory integrity before
creating a private per-attempt directory with fixed filenames, restrictive
permissions, and no symlink or traversal resolution. It materializes only
verified inputs, builds the testbed locally, and invokes the framework with
explicit paths. Concurrent attempts never share mutable input files or working
directories.

Missing required input, invalid YAML or structure, unauthorized references,
unapproved paths/endpoints, digest mismatch, or unavailable inventory prevents
testcase invocation. Report a sanitized preparation/input failure with verdict
`not_run`; do not map it to a testcase failure or infer success. The exact
event/lifecycle mapping requires joint synthetic tests before compatibility is
claimed. No automatic retry follows uncertain worker state.

Persist the immutable snapshot reference and digest with the authorized attempt.
A later attempt may reuse that exact snapshot only by explicit authorization;
changed inputs require a new snapshot and recorded association. Worker
materializations are removed only after termination and necessary evidence
handling are confirmed. If termination is uncertain, preserve or quarantine state
for reconciliation rather than deleting evidence or assuming cleanup.

Digests cover only non-secret input bytes and the manifest; they do not include
worker-local credentials or guarantee reproducibility of device state. Keep the
inventory reference, parameter-set digest, catalogue digest, and environment
identity as distinct evidence.

## Alternatives

1. **Send full YAML including inline credentials.** Rejected: it crosses the
   credential boundary and exposes sensitive values to platform storage, logs,
   and artifacts.
2. **Keep all runtime YAML on the worker and send references only.** Rejected as
   the complete model: it does not support the agreed engineer input experience
   and leaves snapshot identity and authorization unclear.
3. **Immutable credential-free snapshots with worker-local secret resolution.**
   Selected. It gives exact input identity and integrity while preserving
   credential ownership. Traffic-generator provider support remains blocked
   until its local secret-resolution path is defined and tested.

## Consequences and implementation boundary

The existing candidate fields are sufficient: `parameter_set_ref` resolves the
immutable manifest and files, `parameter_set_sha256` verifies the manifest, and
`inventory_ref` resolves immutable credential-free inventory. No schema change
is required by this decision. If a future transport embeds manifest fields or
adds per-file/inventory digests to the job message, review it as a candidate wire
change; do not silently reinterpret a stabilized schema. Contract 1.0 remains
unverified.

Milestone 1 must obtain exact-revision, joint synthetic evidence for file
presence/absence, required-input cases, credential exclusion, reference
authorization, digest verification, isolated materialization, and pre-execution
failures. The current framework catalogue does not identify traffic-generator
input requirements, and inline traffic-generator credentials lack a verified
worker-local resolution path; both remain framework-side blockers.

Later milestones may implement authenticated upload/resolution, persistence,
authorization, retention and audit on the platform, and worker-side local
resolution/materialization and provider credential handling in the framework.
These are separate implementation and approval gates. This ADR does not
authorize production functionality, framework changes, credential provisioning,
or live network tests.

## Approval

The repository owner explicitly approved this decision and its proposed semantics
on 2026-12-04. This records architecture approval only; it is not evidence of
framework implementation, joint compatibility, production controls, or lab
authorization.
