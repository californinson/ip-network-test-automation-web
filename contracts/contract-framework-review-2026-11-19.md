# Contract/framework review — 2026-11-19

## Review status

**Maintainer directions recorded; compatibility evidence not yet accepted.**
Roadmap item 1 remains Proposed. Acceptance of ADR 0004 does not close this review.
This review records source-level evidence and offline schema/fixture validation;
it does not establish worker interoperability or a supported release pair.

## Revisions examined (historical comparison)

| Component | Exact revision / version |
| --- | --- |
| Platform repository | `sky-uk/ip-network-test-automation-web` commit `6602c90907839aa0914a01ca6ba0f63cf5112fa5`; package version `0.1.0`; contract `1.0` candidate |
| Framework repository | `sky-uk/gnsp-ip-network-test-automation` commit `620201b2339bad1f9a0226ab04279ebae3c6eaa7`; `VERSION` `7.5.0` |

The framework worktree and index were clean at the historical inspection.
Existing platform staging has been preserved; no files were staged or unstaged
by the subsequent review. The historical framework revision is the checked-out
source revision, not a claim that the release is available or installed in a
worker environment.

**Authoritative integration baseline (maintainer decision, 2026-11-30):**
framework `origin/main`, version **7.4.0**, not the earlier 7.5.0 checkout.
The current inspected remote-tracking main revision is
`03a847451c1e0ffc7a9c6a04a842392183b6d0d9`; its catalogue records generation
revision `0c9df2ba2706eceff2dfad09f954283561216899`. Preserve both identities:
catalogue generation provenance is not the installed/observed execution revision.
This identifies the locally available `origin/main` snapshot, not an assurance
that a remote branch or installed worker will remain at that revision.

On 2026-11-30, the following files were read from that pinned main commit and
compared with the historical revision: `jobs/universal_job.py`,
`jobs/infer_script.py`, `jobs/job_helper.py`,
`scripts/common/manage_params_file.py`, `scripts/ai/ai_params_file.py`, and
`test_launcher.sh`. `git diff --exit-code <historical-sha> <main-sha> -- <files>`
returned 0 with no differences. The execution-interface findings below
therefore also apply to these files on main / 7.4.0. No framework code was
imported or executed.

## Findings

| Candidate area | Framework evidence at reviewed revision | Assessment |
| --- | --- | --- |
| Selection | `jobs/universal_job.py` `main()` iterates case IDs from a parameter file and calls `resolve_script_path`. `jobs/infer_script.py` resolves vendor/OS or DUT hints, but also accepts a `script` override as an absolute path or a path relative to `testcases/`. Main now includes a generated catalogue. | **Partial source mapping only.** The catalogue exists, but the job does not enforce catalogue approval or digest lookup. The candidate's letter-leading ID constraint rejected 217 numeric catalogue IDs; corrected in this review with synthetic coverage. Arbitrary script overrides remain forbidden by the candidate and must be rejected before invocation. |
| Inputs | `scripts/common/manage_params_file.py` `load_param_file()` and `iter_cases()` load YAML/JSON case parameter maps; `universal_job.py` forwards each case's values to AEtest. The job also optionally loads a traffic-generator parameter file. | **Incompatible.** The framework consumes raw parameter mappings and local testbed configuration, not `inventory_ref` / `parameter_set_ref` identifiers. No candidate reference resolution or non-secret digest verification was found. |
| Revision/environment | The reviewed job invokes the checkout's resolved script and has no requested-revision, observed-revision, or environment negotiation field or check. | **Unsupported.** No immutable requested framework revision or environment identity is enforced or reported. |
| Verdict/lifecycle | In `universal_job.py`, a case is labelled `EXECUTED` after `pyats.easypy.run()` returns and `ERROR` when it raises. The job helper persists these labels. Testcases use AEtest outcomes, but this wrapper does not extract an actual per-testcase verdict into the candidate's event shape. | **Not mappable from current job summary.** `EXECUTED` cannot establish `passed`; the candidate correctly requires `unknown` until actual verdict evidence and aggregation mapping are verified. No worker event/status transport exists. |
| Cleanup | Framework guidance in `docs/error_handling.md` requires restoration in CommonCleanup and describes restoration failures, but the reviewed universal job does not collect a separate cleanup outcome in its summary. | **Not mappable.** Policy/documentation and individual testcase cleanup do not provide the candidate's independently evidenced cleanup field through this job interface. Cancellation/termination evidence is also absent. |
| Reports/artifacts | `jobs/job_helper.py` writes local JSON/CSV summaries in pyATS runinfo. The framework may produce run archives/HTML through its execution tooling, but no candidate artifact metadata exchange, byte/checksum verification, sanitization gate, or platform upload interface was found. | **Unsupported.** File creation is not the candidate's verified artifact publication flow; generation and publishing outcomes cannot be inferred. |
| Worker protocol and recovery | The reviewed files expose a pyATS job interface, not a worker claim/event/upload protocol. No contract negotiation, worker identity, lease fencing, durable deduplication, event ordering, cancellation transport, or recovery protocol was found. | **Unsupported.** These candidate semantics have no implementation to compare. |

## Maintainer feedback and agreed direction (2026-11-30)

Recorded from the maintainer (owner of both repositories). These are agreements
to design against; they are not claims of platform implementation or compatibility.

| Area | Agreement | Status |
| --- | --- | --- |
| Selection | The framework generates `testcase_list.json` in its repository root (vendor/OS groups, testcase IDs, `REQUIRED_PARAMETERS`/`OPTIONAL_PARAMETERS`). The platform will pull it weekly and on a manual UI refresh and cache a snapshot. | Re-inspected at main `03a847451c1e0ffc7a9c6a04a842392183b6d0d9` (merge of sky-uk/gnsp-ip-network-test-automation#108). Catalogue generation revision is `0c9df2ba2706eceff2dfad09f954283561216899`, version `7.4.0`, empty `issues`; **219 entries** (cisco/iosxe 16, cisco/iosxr 108, f5/tmos 51, huawei/hvrp 18, nokia/sros 26). The earlier total of 199 was an arithmetic error, not a catalogue change. The file validates against `contracts/v1/testcase-catalogue.schema.json` and all selections validate against the corrected job schema (ad hoc offline evidence, not checked-in real-data fixtures). No platform fetch/cache/refresh is implemented. |
| Revision evidence | Use framework `origin/main`, version 7.4.0. | Baseline resolved by the maintainer; catalogue generation and actual execution revisions remain distinct. No revision checks were removed from the candidate. |
| Verdict/display | The platform shows `universal_job.py` execution summaries (`EXECUTED` / `ERROR`), never testcase pass/fail. Actual testcase results are shown only in the native pyATS viewer. | Agreed. `EXECUTED` is never mapped to `passed`; `ERROR` is an execution error, not a testcase verdict. Candidate verdict fields remain separate; this display policy does not require verdict extraction into the platform. |
| Cleanup | Cleanup is a testcase responsibility, not enforced by `universal_job.py`; the cleanup outcome stays a separate field needing its own evidence. | Agreed; consistent with the candidate. |
| Results viewer | Worker pull starts a VM-bound viewer; the browser opens its verified URL directly for beta. | [ADR 0004](../docs/decisions/0004-pyats-log-viewer-access.md) accepted by the maintainer, including clarification of the amended alternatives. No platform SSH. Direct HTTP access does not inherit app authentication; production access controls remain unresolved. Requires future viewer messages, not yet implemented. |
| Runtime inputs | Users fill or paste `params.yaml`, `trafficgen.yaml`, `ai_params.yaml` content in the UI. | UX agreed. Validation, non-secret storage, mapping to references and worker file materialization remain unspecified; current job schemas still reject raw YAML. No device credentials may be included. |
| Credentials/identity | Maintainer proposes local Platform VM users for application authentication, and a user Settings section for entering pyATS-encrypted credentials. | **Credential provisioning requires a separate design**, as confirmed by the maintainer. Local login does not resolve device/TestRail secrets or worker identity. Encrypted credential values remain sensitive; encryption is not permission to put them in jobs, logs, artifacts or browser responses. Key ownership, decryption location, storage, transfer, authorization, rotation and compatibility with the current no-platform-credential rule remain unresolved. No credential collection or identity implementation is authorized by this proposal. |
| Launcher reuse | Reuse `test_launcher.sh` through a worker adapter, not directly from the platform. | **Open**; launcher caveats (racy archive lookup, suppressed failures, TestRail publish by environment) need handling. |
| Artifacts/results navigation | An "Open results" action per execution opens its attempt's pyATS archive viewer. A general "My results" action lists the user's authorized executions, from which the user opens a viewer. Files inside each archive are browsed/downloaded through pyATS, not a separate platform file browser. | Agreed. One viewer serves one archive; no combined all-user-archives viewer is claimed. Execution/attempt-to-archive association must come from the worker, not arbitrary paths. If an archive contains multiple testcases, the viewer shows that archive, not an asserted testcase-specific archive. Platform list/start authorization and sanitization remain required; direct beta viewer access has the limitations in ADR 0004. Not implemented. |

## Synthetic evidence and validation

### Candidate change: numeric testcase identifiers

`common.schema.json` now uses a dedicated `testcaseId` definition for selection,
allowing a leading digit as well as a letter. Existing letter-leading IDs remain
valid; inventory/parameter references retain their original constraints. Numeric
IDs are strings, never numbers or platform execution IDs. The synthetic job
fixture now uses `"9000001"`; tests also cover named IDs and transfer of synthetic
catalogue selections to job selections. Negative mutations cover numeric JSON
values, empty IDs and trailing newlines; path/script rejection remains covered.

This is an explicit **candidate wire-constraint change**: old 1.0-candidate
validators reject newly accepted numeric strings. The candidate version is
retained before stabilization under the documented review policy, not declared
compatible with old validators. Both repositories must review the revised
candidate; no released worker compatibility or negotiated version is implied.

The platform's checked-in fixtures are synthetic and contain no framework,
credential, TestRail, or lab data. The offline contract suite validates the
candidate's schema/reference constraints and positive/negative fixtures. Two
additional negative mutations explicitly assert that raw case parameter maps
and script-path overrides are rejected by the candidate. Those checks validate
the candidate's restriction; they do not prove the framework enforces it.

The contract fixtures do **not** represent observed framework messages. No
framework-side synthetic adapter, event producer, or contract mapping exists
in the reviewed revision, so no end-to-end positive/negative interoperability
test can honestly be reported.

Executed offline checks:

- `cd backend && ../.tools/python/bin/uv run --frozen pytest ../tests/contract -q`:
  **75 passed**.
- `ruff check tests/contract`: **passed**.
- `ruff format --check tests/contract`: **passed**. The modified test module was
  formatted using the repository formatter.

Ad hoc read-only validation loaded `testcase_list.json` with `git show` at the
exact main commit above and passed it through the offline catalogue validator.
Each of its 219 vendor/OS/ID selections was substituted into the synthetic job
fixture and validated: 217 failed the old ID pattern and all 219 pass the revised
pattern. This checks only selection shape, not catalogue authorization, worker
execution, parameters, or the safety of any real testcase.

## Remaining blockers for item 1

Update (2026-12-01): platform-side `archive-association`, `viewer-request` and
`viewer-status` candidate schemas, synthetic fixtures and a pure configured
URL-policy helper have been added. They implement shape and URL policy checks
only, not authenticated ingestion, persistence, execution listing or viewer
startup. The worker must still demonstrate exact archive association and shared
message mapping. No new framework revision has been verified for these messages.
Settings provisioning of the existing encrypted local credential format is
recorded in proposed ADR 0006; unresolved controls still block collection.
Focused validation on 2026-12-01: from `backend/`,
`uv run --frozen pytest tests/test_viewer.py ../tests/contract -q` passed 127
tests; `uv run --frozen ruff check . ../tests/contract` and
`uv run --frozen mypy src` passed. These are offline checks only.

Additional platform-only evidence (2026-12-01): a pure ready-link binding check
now rejects cross-request/execution/attempt/correlation/archive/worker snapshots,
non-ready states and invalid/expired deadlines before URL validation. The
synthetic association/request/status fixtures are exercised together. The same
focused pytest command now passes **154 tests**; Ruff and source Mypy pass.
These checks assume schema-validated snapshots and a trusted assignment; they
do not establish authorization, durable ordering or framework interoperability.

- **Input delivery and credentials:** filling/pasting the three YAML files is an
  agreed UX, not a transport/storage specification. Decide how validated,
  immutable non-secret snapshots are associated with `parameter_set_ref` and
  delivered to the worker, including optional-file absence, digests and rejection
  of execution/path/endpoint overrides. The proposed Settings credential feature
  requires a separate design; encrypted credentials cannot be treated as
  ordinary non-secret input. No raw YAML or secret transport was added.
- **Viewer contract:** candidate startup/ready/error/expired payloads now exist;
  session limits and authorization/ownership mapping remain unresolved. Do not equate viewer
  failure with a testcase failure. Worker-owned archive association must be
  verified; the launcher's newest-file heuristic is not sufficient evidence.
- **Framework-side synthetic evidence:** main has no tracked `tests/` suite or
  candidate worker adapter to demonstrate the positive/negative mappings. No
  framework worktree files were changed. The launcher was not run: it invokes
  real pyATS and may contact devices or external services.

Stop before implementing the unresolved architecture or later roadmap items.
After the decisions, both repositories need synthetic mapping evidence and a
reviewed compatibility record before final maintainer acceptance.

## Compatibility conclusion

**No supported platform/framework release pair is established.** The historical
pair above is a source comparison of an unverified platform contract candidate
against framework 7.5.0 at the exact commit listed above, and is **not
compatible as implemented** for selection, runtime inputs, revision evidence,
verdict/cleanup mapping, artifact publication, or worker protocol. The
candidate may remain useful as a proposed boundary, but both repository owners
must agree on a mapping and synthetic adapter behavior before compatibility can
be claimed. Framework main / 7.4.0 is now the agreed target; its execution
interfaces and catalogue have been re-inspected as recorded above, but worker
interoperability is still unverified.

No TestRail service, lab, worker, or device was accessed or exercised for this
review.

## Platform-side follow-up — 2026-12-04

The platform candidate at review start,
`f6765d28bab633930e87f49e3884178734aa8ccc`, had a schema inconsistency: the
testcase-catalogue entry pattern accepted uppercase and underscore-leading IDs,
while the execution-job selection pattern did not. An offline probe confirmed
that a synthetic `UpperCase_ID` was accepted by the catalogue schema but
rejected by the job schema. The platform candidate now broadens the shared job
ID pattern and adds positive catalogue-to-job plus negative path-shaped
synthetic coverage. This is a candidate wire-constraint change, not evidence
that the framework emits such IDs or that its adapter accepts them.

The platform contract and pure viewer checks passed 155 tests before this
change; post-change verification is recorded in the platform session log.
Framework main at `03a847451c1e0ffc7a9c6a04a842392183b6d0d9` was not modified or
executed. The `dirty: false` catalogue requirement is newer than the historical
catalogue inspection and still needs exact-revision framework-generator
evidence. All compatibility conclusions above remain unchanged.

### Framework-side work still required (separate repository; not performed)

The following are acceptance evidence or implementation tasks for the framework
owner. They are not authorization to modify this repository or run lab tests.

| Area | Required framework-side change or synthetic verification |
| --- | --- |
| Catalogue and selection | Update/test the generator to report truthful `dirty: false`, generator revision and framework source revision; validate its real output at the exact pinned framework revision. Add synthetic clean/dirty/error cases. Verify selected IDs resolve only through catalogue `(testcase_id, vendor, os)` entries; reject unknown entries and script/path overrides. |
| Runtime inputs | ADR 0007 now defines immutable `parameter_set_ref` / `inventory_ref` semantics and test-only platform validation. Framework-side synthetic verification remains required for manifest and content digests, exact attempt association, input presence/default behavior, authorization, isolated materialization, and fail-closed preparation errors. Keep device/TestRail credentials local; traffic-generator credential resolution and required-input catalogue metadata remain unresolved. Do not use real credentials. |
| Revision/environment | Before invocation, compare the requested immutable revision and approved environment with the installed framework; reject unavailable/mismatched values before testcase execution. Emit the observed revision/environment on status evidence. Test matching and mismatch cases synthetically; keep catalogue-generation revision distinct from execution revision. |
| Execution identity/status | Implement a worker adapter that preserves `job_id`, execution/attempt/correlation IDs and assignment identity; add a durable synthetic journal/event producer with stable event IDs and monotonic sequence across restart, duplicate delivery, replay and out-of-order cases. Map only the existing `EXECUTED`/`ERROR` summary; leave testcase verdict `unknown` and cleanup `unknown` unless separate evidence supports them. Worker authentication and lease/transport semantics still require their own agreed design. |
| Cleanup and cancellation | Add framework-owned evidence for cleanup/restoration, termination and cancellation rather than inferring them from process exit or summary labels. Synthetic success/failure/unknown cases must keep lifecycle, verdict and cleanup independent; no live lab action is needed for these tests. |
| Artifacts and archive association | Identify the final archive for the exact attempt after any repacking; calculate size and SHA-256 from the actual bytes and publish one immutable association. Test missing archive, mismatched attempt/checksum, duplicate/conflicting IDs and late/repacked archive cases. Do not select by newest-file heuristic. Demonstrate sanitization policy separately before any viewer use. |
| Viewer adapter | Consume the fixed request by request/execution/attempt/archive identity; resolve only the associated archive; make duplicate requests idempotent; enforce deadlines/session capacity; report ready only after verifying actual bind host and port. Add synthetic wrong-archive, expired, missing-archive, startup-failure and ready-URL cases without starting pyATS or opening a lab connection. |
| Joint evidence | At each tested pair, record exact platform and framework commit IDs, generator revision, commands and positive/negative mapping results. Compatibility remains unclaimed until both repositories review that evidence. |

Viewer operation with lab data remains separately gated: ADR 0005 C2 workstation
access and C5 session limits/port range require owner confirmation, and no
framework-side synthetic result satisfies those controls.

### Runtime-input mapping decision (2026-12-04)

The owner accepted [ADR 0007](../docs/decisions/0007-runtime-input-snapshots.md).
The supplied Automation Framework checkout was at
`6fd05a9563d2a7e9abc301906a3129f810af67d6`; the reviewed execution and input
source files were unchanged from the agreed baseline
`03a847451c1e0ffc7a9c6a04a842392183b6d0d9`. This read-only source review
confirms that `params.yaml` is required, traffic-generator configuration is
optional and injected only for listed cases, and AI parameters are optional
global defaults. It also confirms strict duplicate-key YAML parsing and
worker-local testbed construction from credential-free inventory plus local
credentials. Documentation examples show traffic-generator provider credentials
inline in `trafficgen.yaml`; the reviewed source does not establish a local
secret-reference mechanism.

ADR 0007 defines `parameter_set_ref` as an authorized immutable snapshot
reference, `parameter_set_sha256` as the digest of its canonical manifest, and
`inventory_ref` as an immutable credential-free inventory reference. Existing
candidate fields suffice; no schema change was made. Before compatibility can be
claimed, framework-side synthetic evidence must verify the manifest and file
digests, input presence and validation semantics, exact attempt association,
authorization, private materialization, and fail-closed pre-execution behavior.
Required traffic-generator input metadata and a worker-local secret-resolution
path remain blockers. No framework code was changed or executed, and no live
network test was run.
