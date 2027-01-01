# Worker contract 1.0: unverified candidate

**Status: candidate only. Not validated against a real worker.** The platform and
framework repositories must verify and approve this contract together before
claiming integration compatibility. A source review against one exact framework
revision found material mapping gaps; see the
[joint review record](contract-framework-review-2026-11-19.md). No compatibility
is claimed.

These Draft 2020-12 JSON Schemas define proposed payloads, **not implemented HTTP
interfaces**. Claim, renewal, cancellation, negotiation, event acknowledgements
and artifact transfer endpoints are not implemented or specified as usable APIs.
FastAPI's generated `/api/openapi.json` separately documents only liveness/version.

## Files and validation

| Schema | Meaning |
| --- | --- |
| [`v1/execution-job.schema.json`](v1/execution-job.schema.json) | One approved implementation selection for one execution attempt |
| [`v1/worker-event.schema.json`](v1/worker-event.schema.json) | Worker execution/status snapshot with identity and ordering |
| [`v1/artifact-metadata.schema.json`](v1/artifact-metadata.schema.json) | Artifact identity, association, display metadata and expected checksum |
| [`v1/common.schema.json`](v1/common.schema.json) | Shared identity, inputs, selection, reproducibility and outcome definitions |
| [`v1/archive-association.schema.json`](v1/archive-association.schema.json) | Worker-owned final archive association with an execution/attempt |
| [`v1/viewer-request.schema.json`](v1/viewer-request.schema.json) | Worker-pulled open request using opaque identities only |
| [`v1/viewer-status.schema.json`](v1/viewer-status.schema.json) | Independent viewer starting/ready/failed/expired/stopped snapshot |
| [`v1/parameter-set-manifest.schema.json`](v1/parameter-set-manifest.schema.json) | Immutable exact-byte manifest for required and optional runtime YAML files |
| [`v1/inventory-manifest.schema.json`](v1/inventory-manifest.schema.json) | Immutable credential-free inventory content identity |

All envelopes require `contract_version: "1.0"` and reject extra properties.
Shared definitions use `$ref`; `.invalid` `$id` URLs are identifiers, not
network locations. UUIDs are lowercase canonical strings. Timestamps are RFC 3339
UTC with a trailing `Z`; validation requires a `FormatChecker`, not just `format`
annotations. Identifiers/references are case-sensitive.
Pattern end assertions use `(?![\s\S])` rather than `$` so a trailing newline
cannot bypass full-string validation.

Offline tests register each checked-in schema locally, validate schema syntax
and all references, and reject any unregistered resource rather than fetch it.
Runtime-input tests check manifest shape, file presence, fixture byte integrity,
authorization binding and isolated per-attempt materialization.
The synthetic manifest digest uses canonical JSON over schema-constrained
manifest values and binds exact present-file hashes plus explicit optional-file
absence.
Run from the root:

```sh
cd backend
uv run --frozen pytest ../tests/contract
```

[Fixtures](../tests/contract/fixtures/README.md) are **synthetic test data only**.
Negative fixtures are explicit mutations of positive ones. Passing schema tests
proves shape/format constraints, not transport interoperability, authorization,
framework execution, state-machine safety or artifact sanitization.

## Identity, selection and reproducibility

`context.execution_id` is the platform's execution identity, **never a TestRail
run ID**. `attempt_id` identifies a specific authorized attempt; any later safe
retry gets a new attempt ID. `correlation_id` connects related platform activity
without granting permission or replacing the attempt association. `job_id` is
the immutable queued work identity; delivery retries preserve it. Any future
TestRail identifiers belong in a separate integration mapping, not these fields.

A testcase ID alone identifies neither a vendor implementation nor an execution.
Selection is the combination of catalogue digest, `testcase_id`, `vendor`, `os`
and requested framework revision. This initial candidate models one selection
per job, not suite/multi-selection expansion; grouping semantics need later
agreement without silently changing job identity.

**Candidate revision (2026-11-30):** job `testcase_id` now accepts digit-leading
strings as well as existing letter-leading IDs, matching numeric framework
catalogue identifiers. Other approved references are unchanged. This expands
the wire constraint: previous 1.0-candidate validators reject these numeric
strings. Version 1.0 remains an unverified pre-stabilization candidate; coordinated
review is required, not assumed compatibility. See the review record for the
pinned framework evidence and synthetic positive/negative coverage.

**Candidate revision (2026-12-04):** job `testcase_id` accepts the catalogue
schema's uppercase and underscore-leading identifier forms as well as numeric
and lowercase named IDs. This closes a platform-side inconsistency: an ID could
previously validate in a catalogue but fail when selected in a job. Synthetic
fixtures cover catalogue-to-job mapping and continue to reject path-like IDs.
This is a candidate constraint expansion only; it does not establish that the
framework emits these forms or that either repository is interoperable.

**Candidate revision (2026-12-29):** job `vendor` and `os` also accept the
catalogue's digit- and underscore-leading keys. A shared definition makes every
valid catalogue vendor/OS key selectable. Previously valid job values remain
accepted. Older candidate validators reject the newly accepted keys.

`runtime_inputs` is deliberately narrow: approved `inventory_ref` and
`parameter_set_ref` identifiers only. Under
[ADR 0007](../docs/decisions/0007-runtime-input-snapshots.md), `parameter_set_ref`
identifies an immutable authorized manifest of exact bytes for required
`params.yaml` and optional `trafficgen.yaml` / `ai_params.yaml`;
`parameter_set_sha256` hashes the canonical manifest. `inventory_ref` identifies
immutable, credential-free inventory, never a path or generated testbed.
References require authorization and resolve to fixed names, not arbitrary paths.
No raw YAML, arbitrary parameter map, URL, script, shell command or unrestricted
path is accepted as a job field. The engineer-supplied YAML is designed to be
stored as validated snapshot content; credential-bearing content is prohibited.
The worker resolves device credentials and builds its testbed locally. Current
traffic-generator examples include inline credentials and no local secret
resolution mapping has been verified, so those configurations remain unsupported
until framework-side design and synthetic evidence exist. ADR 0006 remains
Proposed; this is not a saved-profiles or credential-provisioning implementation.
The supplementary manifest schemas do not alter the execution-job reference
fields or define a transport message. The test resolver verifies reference
authorization and digest consistency against synthetic registries. Framework
verification still needs to demonstrate provider-specific validation and
isolated worker materialization.

`requested_framework_revision` is a full immutable Git SHA-1/SHA-256 object ID,
not `main`, a tag or an arbitrary checkout instruction. The worker must reject
unavailable or unapproved revisions before touching the lab. `reproducibility`
records digests of the approved non-secret catalogue/parameter snapshots and an
approved environment ID. It must not hash/embed credential-bearing material as
an excuse to transfer it.

Optional event `observed_framework` records the actual resolved revision and
environment once known. Mismatches must prevent execution and be explicitly
reported through the future protocol. These fields help explain runs but cannot
guarantee reproducibility of external device state, traffic or mutable lab
resources. How catalogue snapshots and environment IDs are built is unverified.

## Independent outcome dimensions

Events contain a full `status` snapshot, not an ambiguous single success flag:

| Dimension | Candidate values / interpretation |
| --- | --- |
| `lifecycle` | `queued`, `claimed`, `preparing`, `running`, `cancellation_requested`, `completed`, `cancelled`, `interrupted`, `unknown` |
| `verdict` | `not_run`, `passed`, `failed`, `errored`, `skipped`, `inconclusive`, `unknown`; must come from actual test evidence |
| `cleanup` | `not_started`, `in_progress`, `succeeded`, `failed`, `not_required`, `unknown`; independent restoration evidence |
| `report_generation` | `not_started`, `generating`, `generated`, `failed`, `unknown` |
| `report_publishing` | `not_started`, `in_progress`, `published`, `failed`, `unknown` |
| Optional `framework_summary` | Legacy `EXECUTED` / `ERROR`; `UNKNOWN` is an adapter sentinel, not a claimed framework output |

The existing universal-job summary can report **EXECUTED or ERROR**.
**EXECUTED does not mean PASSED.** Process completion or exit code alone proves
neither a passing testcase nor successful cleanup. Actual pyATS verdicts and
aggregation rules must be ingested and verified with framework maintainers.
Until that evidence exists, keep the verdict `unknown`, even for `completed`.

The maintainer's agreed display policy is stricter than the candidate's available
fields: the platform UI shows universal-job execution summaries (`EXECUTED` /
`ERROR`), never testcase pass/fail. Actual testcase verdicts are viewed only in
the native pyATS viewer. Keeping independent outcome fields in the candidate
does not require displaying them or implementing verdict extraction.

Users will fill or paste `params.yaml` and, where applicable, `trafficgen.yaml`
and `ai_params.yaml` content in the UI. ADR 0007 defines the immutable snapshot
mapping; this does not make raw YAML a valid job field. Snapshot payloads are
validated content resolved through `parameter_set_ref`, with credentials
excluded.
Artifact browsing/downloads use the native pyATS viewer, not a separate platform
file browser. "Open results" per execution and a general "My results" list of
the user's authorized executions lead to a single-archive viewer, using
worker-reported execution/attempt-to-archive association. A combined viewer for
all user archives is not claimed.
Viewer startup will use worker pull and a direct browser URL for beta under
[ADR 0004](../docs/decisions/0004-pyats-log-viewer-access.md); its messages are
defined as candidate payloads below, not implemented worker or browser APIs.

### Archive and viewer candidate additions (2026-12-01)

These are new message kinds under the unverified 1.0 candidate, not additions to
execution events. Older receivers do not support them; coordinated review and
explicit capability negotiation are required before delivery. No released
compatibility is implied and existing execution payload shapes are unchanged.

The worker publishes an `archive-association` only after identifying and verifying
the final archive, including any launcher repacking. `archive_ref` is an opaque
UUID, not a path or URL. Association identities and checksum must be immutable;
conflicting reuse must be rejected, never resolved by selecting the newest ZIP.
The platform must bind the association to the assigned worker and stored attempt.
Schema validity alone does not establish that association or sanitize an archive.

Archive availability is independent of testcase verdict, execution lifecycle,
cleanup and report publishing. The platform enables **Open results** for an
authorized user when a verified archive association exists for that exact
attempt. A failed or errored testcase can have a ready archive. A terminal
execution with no verified association may still be packaging its archive.
An interrupted attempt is eligible if the framework verifies an archive for
it. If repacking fails, the worker may offer the original archive after
verifying that it belongs to the attempt and meets the same access and content
requirements. Calculate the checksum and size from the bytes actually offered.

An authorized `viewer-request` carries the same context and archive reference,
a stable request ID, creation time and expiry. Retransmission must not start
another viewer. Expiry is the session deadline, not permission to stop execution
or release lab resources. No platform-supplied host, port, path or argv is allowed.

`viewer-status` snapshots carry request/event IDs, context, archive reference,
worker ID, sequence and observation time. `ready` alone requires URL and expiry;
`failed` alone requires a fixed error code, not raw process output. Other states
carry neither a URL nor an error code. State transitions, durable deduplication,
authenticated worker ownership, association matching, creation/expiry ordering,
deadline enforcement and sequence handling remain future ingestion requirements.
The platform may offer **Open results** before a viewer session starts. It
only exposes the viewer URL after the current session is verified as ready.
Viewer expiry removes that URL and leaves archive availability and execution
outcomes independent.

The local demo's HTTP status response exposes `status`, `verdict` and
`archive_status` separately. The demo keeps polling while the archive is
`pending`, including after a terminal execution status. The preview and ZIP
are offered only when the archive is `ready`. An archive generation error
sets `archive_status` to `unavailable` and preserves the testcase verdict.
The demo HTTP contract appears in OpenAPI. The worker message shapes are
unchanged.

The pure backend `validate_viewer_url` helper enforces an explicitly configured
scheme, exact host and allowed ports, and accepts only canonical root URLs without
userinfo, query, fragments or embedded tokens. It performs no network requests.
Callers must authorize access, validate the message and ownership, and enforce
expiry before using it. It is not yet wired to an endpoint or frontend; no
authentication, durable request storage, worker polling or execution listing
exists. Port ranges and session limits are not silently defaulted.

The pure `validate_ready_viewer` helper additionally compares a schema-validated
status snapshot with a trusted request and worker/archive assignment. It rejects
mismatched request, execution, attempt, correlation, archive or worker identities;
non-ready states; missing URLs/deadlines; naive timestamps; future observations;
expired sessions; and deadlines exceeding the request's expiry. It then applies
the URL policy above. Typed snapshots are internal inputs, not wire parsers.
The caller must validate wire schemas, establish the trusted archive/worker
binding, authorize the user, and choose the latest durably ordered status first.
The helper is not an ingestion state machine, authentication or replay defense.
Offline tests map the shared synthetic archive/request/status fixtures into
these checks; they do not execute framework code or contact a viewer.

`completed` means execution has finished, not that tests passed, restoration
succeeded, reports were generated, or publishing finished. `interrupted` means
there is evidence the attempt could not complete normally; `unknown` represents
insufficient evidence, including ambiguous loss of worker contact. Do not
rewrite either as a pass or as safely cleaned up.

Schemas intentionally allow unknown verdict/cleanup with completed, interrupted,
or cancelled lifecycle. They cannot validate historical transitions or prove
the truth of a worker's assertion. A later ingestion state machine must validate
legal transitions, ownership and evidence; the presence of `queued` in an enum
does not authorize a worker to regress a running execution.

## Delivery, event ordering and deduplication

Delivery is potentially **at least once**, not exactly once. Repeating a claim
response, job, event or upload must not cause another lab execution.

Each event has a stable `event_id`, attempt association, `worker_id`, `lease_id`,
positive integer `sequence`, and `occurred_at`. Retransmission keeps the original
ID, sequence and body. Sequence is monotonically increasing within an attempt;
the worker must persist it across restarts, not reset it. Timestamp is observation
time, not the ordering authority; the platform adds its own receipt timestamp.

The future platform must durably deduplicate event IDs. An identical duplicate
is acknowledged without reapplying effects; reuse of an ID or attempt sequence
for different content is a conflict, not a harmless overwrite. Check event
identity/association before state updates. Persist late events for history,
flag gaps for reconciliation, and never let out-of-order snapshots regress
current state. Sequence alone does not override authorization or legal transition
checks. Acknowledgement semantics, gap recovery and persistence transactions need
joint protocol design.

Duplicate delivery of the same job/attempt must use a durable worker journal
before process launch. Retries of network delivery are not retries of a lab
action. Deduplication is a requirement, not something schema validation implements.

## Claim/lease ownership, loss and recovery

The platform must atomically assign a claim/lease to an authenticated worker,
bind it to an attempt, and durably record renewal and expiry. `lease_id` in
events is an ownership reference, not a secret credential. Job payloads do not
grant leases: the future claim response/transport must carry the authenticated
assignment. Claim API, renewal interval, expiry duration, fencing and durable
queue algorithm remain open.

Workers must confirm ownership before starting disruptive actions. The platform
must reject stale workers' state mutations or quarantine their evidence for
operator reconciliation instead of applying it to a new owner. Local execution
journals, startup reconciliation and fencing behavior need cross-repository
tests; a database lease alone cannot stop a disconnected process or a device
action already in progress.

**An expired lease must not automatically relaunch work or release lab resources.**
The worker might still be running, unable to report, or cleaning up. Record an
unknown/interrupted outcome as evidence warrants, quarantine reservations, and
reconcile with the worker/operator. Preserve late evidence with its original
attempt and lease identity.

Only an explicit safety-checked, authorized decision may create another attempt:
verify termination, cleanup/restoration, reservation ownership, and suitability
for retry. Resource release also needs verified safety or a documented authorized
recovery decision. Never promise exactly-once execution or automatic retries of
potentially disruptive lab actions.

## Cancellation

`cancellation_requested` records intent only. Delivery/acknowledgement of that
request is not proof of process termination. The worker may mark `cancelled`
only after confirming termination; cleanup is still a separate outcome and can
remain `unknown` or `failed`. A disconnect or timeout is not confirmation.

Do not release reservations until restoration is verified or an authorized
operator resolves the unsafe state. Cooperative pyATS cancellation, process
termination boundaries, traffic-generator stop behavior, partial cleanup and
manual recovery all require framework verification. No cancellation API exists.

## Artifact semantics

Artifacts have their own UUID and owning execution/attempt/correlation context,
timestamp, kind, display basename, declared media type, nonnegative byte count
and SHA-256 checksum. Metadata never contains device credentials, tokens,
credential-bearing testbeds, absolute storage paths or public download URLs.
The metadata contract does not define storage keys or expose the Automation VM.

An eventual ingestion service must verify authenticated assignment/ownership,
actual bytes/size/checksum, quotas, content policy and sanitization before
publication. A repeated artifact ID with identical verified content may be
idempotent; different content under that ID must be rejected, not overwritten.
Media types/filenames are untrusted; `kind: "other"` is not blanket upload approval.
HTML reports need isolated serving and every download needs authorization.
See [security.md](../docs/security.md). No upload/download is implemented.

## Version negotiation and compatibility policy

Platform version, framework revision and contract version are independent.
Before claiming work, a worker must advertise its supported exact contract
versions and approved capabilities; the platform must select an explicit common
version. No overlap means no dispatch and an explicit compatibility error.
The negotiation API/authentication/error envelope is future work, not an
endpoint promised by these schemas.

Currently only the literal **1.0 candidate** validates. No released worker/platform
compatibility matrix exists and neither repository can claim compatibility from
these offline tests alone. Stabilization requires both repositories to verify
fixtures, actual mapping and failure/recovery behavior and record tested release
pairs, owners and evidence in a compatibility matrix.

Once published, schemas and semantics are immutable at their paths/IDs. Retain
old schemas while supporting them; publish new versions at new paths and IDs
(for example `v1/1.1/` for a future 1.1 version, or `v2/` for 2.0), with new
fixtures and explicit migration/deprecation guidance. Never silently replace the
meaning of 1.0. Candidate revisions before stabilization still require an explicit
change description and review in both repositories.

Changing required fields, constraints, identifiers, enums or safety semantics is
breaking and requires a new major version after stabilization. Because objects
reject extra properties, even adding optional fields is **not** automatically
wire-compatible with 1.0 receivers. A minor extension may only be sent under a
separately negotiated new version, with old behavior preserved and explicitly
tested; never send unknown fields to an older consumer. Documentation-only fixes
that do not alter validation/meaning can retain the version.

## Assumptions requiring framework verification

| Assumption or gap | Evidence needed before integration claims |
| --- | --- |
| Discoverable approved testcase catalogue with vendor/OS disambiguation | Actual framework layout, IDs, variants and catalogue generation agreement |
| Stable invocation interface for one selected implementation | Verified entrypoint and mapping to existing Python/pyATS jobs; no arbitrary commands |
| Approved inventory/parameter references and deterministic non-secret digests | Existing YAML validation, local testbed generation, credential separation and snapshot rules |
| Requested/observed immutable revisions and environment identities | Release/install policy, supported versions and safe rejection of unavailable revisions |
| Actual pyATS verdicts separate from universal-job EXECUTED/ERROR | Machine-readable result extraction, partial/aggregate mapping and negative examples |
| Independent cleanup/cancellation evidence | Framework hooks, termination behavior, device/traffic-generator restoration and loss scenarios |
| Safe artifact collection and repeatable publication | Actual report/ZIP/JSON/CSV locations, media types, sanitization and upload policy |
| Durable journal, sequence, duplicate/lease-loss handling | Worker implementation and cross-repository recovery tests |
| TestRail mapping and ownership | Separate external IDs, credentials on the automation side, and reporting semantics without treating publication as test verdict |

The next integration milestone should use synthetic work and messages first,
not live network actions. Worker code and framework changes remain in the
automation repository.

## Testcase catalogue

`v1/testcase-catalogue.schema.json` is the platform-side schema for the framework-generated `testcase_list.json` (display/selection metadata only; not a worker message). It requires `dirty: false`; a dirty or unavailable worktree-cleanliness status must not produce an accepted catalogue. The field is provenance reported by the generator, not something JSON Schema can independently verify. This makes clean provenance explicit in the candidate and rejects older candidate catalogues that omit the field. The schema also rejects non-empty `issues`, non-SHA revisions, unexpected entry fields and path/parameter values outside the expected patterns. It is unverified and does not establish framework compatibility.
