# 0006: User-isolated credential provisioning

**Status:** Proposed (direction agreed; implementation controls unresolved)

**Date:** 2026-12-01

## Context

The maintainer requested Settings-based provisioning of existing pyATS-encrypted
credentials. The framework already keeps `testbeds/credentials.yaml` and generated
testbeds out of Git. Its builder consumes encrypted credentials locally. Git
exclusion is not transport, access control or multi-user isolation.

ADR 0001, security.md and ADR 0005 control C4 currently prohibit credentials in
the platform. This proposal does not silently supersede those requirements.

## Proposed decision

Use a separate credential-provisioning channel, never execution jobs, parameter
bundles, reports or artifacts:

- The user submits encrypted credential material through an authorized Settings
  operation; do not return stored values to the browser or log request bodies.
- The worker retrieves authorized updates through worker-initiated authenticated
  HTTPS. No platform SSH, arbitrary path or command is introduced.
- Only the Automation VM holds the pyATS decryption configuration. Values must be
  compatible with that configuration; an `%ENC{...}` prefix alone proves nothing.
- The worker maps opaque user/profile identities to protected local locations.
  Users cannot choose filesystem paths. Credentials and generated testbeds must
  be user-isolated, with attempt-isolated generated output; never overwrite the
  shared default credential/testbed files for concurrent users.
- Validate before atomic activation, use restrictive permissions, and do not
  expose existing valid credentials to a failed replacement. Running attempts
  must not change credentials implicitly when a user updates Settings.

The Settings direction and worker-pull/user-isolation approach were agreed in
the maintainer conversation on 2026-12-01. The following choices remain open:
platform persistence versus transient encrypted delivery, encryption at rest and
key ownership, authenticated user-to-framework-profile binding, enrollment,
rotation/revocation/deletion, delivery acknowledgement and retention/backups.
Device, traffic-generator and TestRail credential formats must be verified
separately; support for one is not evidence for the others.

## Alternatives

Manual local provisioning remains the supported baseline. Shared mutable files
for all users, credentials inside ordinary YAML bundles and platform SSH are
rejected. Moving decryption keys into the platform would enlarge the trust
boundary and is not authorized by this direction.

## Consequences and approval

Implement no credential collection or provisioning endpoint until the unresolved
controls are accepted and the affected security/architecture records explicitly
superseded. Local application accounts do not themselves implement secure
sessions, worker identities or device credential isolation.

Owners: platform/framework maintainer with identity and operations owners.
Approval of the complete design is pending. No credential was read, transferred,
stored or tested as part of this proposal.
