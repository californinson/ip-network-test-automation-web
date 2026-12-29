# Synthetic contract test data

These are not worker messages captured from a lab, approved testcases, real
inventories, artifacts, credentials, or verified integration examples.
All UUIDs, revisions, checksums, vendors, and parameter references are synthetic.
The artifact fixture does not reference a real file and its checksum is not a
content checksum for any supplied artifact.

`valid/` holds complete example messages. `invalid.json` holds negative fixtures
as single mutations of a named valid fixture, with the expected validator and
error path. Tests reconstruct and reject each message. This keeps the reason for
failure visible without duplicating whole envelopes. Negative job mutations
include raw case parameters and a script-path override: the candidate rejects
these even though the reviewed framework currently accepts those input forms.

`executed-unknown-event.json` intentionally has a completed process, an
`EXECUTED` framework summary, an **unknown verdict**, unknown cleanup, and failed
publishing. These are independent dimensions, not a successful lab result.

`valid/testcase-catalogue.json` is a synthetic catalogue (fake vendor/OS and IDs), not a copy of the framework's file.

The job fixture uses a synthetic numeric-string testcase ID. Selection tests also
cover named and uppercase/underscore IDs and synthetic catalogue-to-job
selection with digit-leading vendor and underscore-leading OS keys. Numeric
JSON values, empty IDs, path-shaped IDs and trailing
newlines are rejected. This covers candidate constraints, not a framework
adapter or an approved real selection.

`archive-association`, `viewer-request` and `viewer-status` are synthetic candidate
messages, not observed worker output. The archive has no corresponding bytes;
its size and checksum are placeholders. Contract tests cover state-specific
fields, paths/commands, invalid states and URL shape. Deployment host/port policy
is tested separately by the pure backend helper; JSON Schema does not enforce
configured hosts, ownership, expiry ordering or history.

`parameter-set-manifest.json`, `parameter-set-manifest-optional-omitted.json`,
and `inventory-manifest.json` describe only the synthetic YAML files under
`runtime-inputs/`; their SHA-256 values match those exact bytes. They contain no
real inventory, credentials, worker data, or approved reference. Contract tests
validate manifest shape. `test_runtime_inputs.py` checks optional-file presence,
exact byte lengths and digests, authorization for the selected attempt and
testcase, and private per-attempt materialization and cleanup.
`runtime_inputs.py` resolves synthetic bytes from in-memory registries. It
allows only the fixture YAML shapes, including empty AI defaults, and uses an
explicit hostname allowlist for synthetic inventory and traffic-generator
configuration.
