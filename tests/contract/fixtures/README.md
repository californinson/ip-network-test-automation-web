# Synthetic contract test data

These are not worker messages captured from a lab, approved testcases, real
inventories, artifacts, credentials, or verified integration examples.
All UUIDs, revisions, checksums, vendors, and parameter references are synthetic.
The artifact fixture does not reference a real file and its checksum is not a
content checksum for any supplied artifact.

`valid/` holds complete example messages. `invalid.json` holds negative fixtures
as single mutations of a named valid fixture, with the expected validator and
error path. Tests reconstruct and reject each message. This keeps the reason for
failure visible without duplicating whole envelopes.

`executed-unknown-event.json` intentionally has a completed process, an
`EXECUTED` framework summary, an **unknown verdict**, unknown cleanup, and failed
publishing. These are independent dimensions, not a successful lab result.
