# Security requirements and production blockers

## Current security posture

**Production authentication and authorization are not implemented. This scaffold
must not be deployed as a production service.** The API exposes liveness, version,
documentation and the local synthetic execution demo. Development commands bind
to `127.0.0.1`; Vite proxies
local API requests. The only documented exception is the
[test VM setup](development.md#testing-on-an-ubuntu-test-vm): the frontend server
listens on the VM's IP for browser testing while the backend stays on loopback.
That exposes an unauthenticated service, so restrict network access to known
workstations and never use real credentials, lab data or worker connections there.

Everything below is a requirement for later implementation, not a control claimed
to exist today. Passing mock or contract tests is not security approval, lab
integration validation or production readiness.

[ADR 0004](decisions/0004-pyats-log-viewer-access.md) records a maintainer-accepted
beta exception: worker-pull startup of a VM-bound HTTP pyATS viewer opened directly
by the browser. The owner's accepted risk for that exception, with its controls,
review date and expiry, is recorded in [ADR 0005](decisions/0005-accepted-risk-beta-lab-viewer.md). Platform authorization gates the startup request, not subsequent
viewer traffic. Network restrictions and sanitized archives are required; lack of
TLS and per-user viewer authorization remains a production blocker. This does
not permit platform SSH, arbitrary commands, or direct device access.

## Identity and authorization

Use approved corporate OIDC/SSO. Organizational owners must choose the issuer,
client registration, redirect URIs, group/role mappings, session model, logout,
token lifetime, MFA requirements and service access policy. Do not invent these
values. Validate issuer/audience/signatures/expiry and plan key rotation.

The maintainer proposes local Platform VM user accounts for application
authentication. This is not implemented and does not yet replace the production
OIDC requirement: account provisioning, application sessions, authorization,
lockout and revocation need an identity decision. Application accounts are not
device/TestRail credential profiles and do not authenticate the beta viewer.

A user Settings feature accepting pyATS-encrypted credentials is a maintainer
proposal requiring a separate design, not an exception to the credential rules
below. Ciphertext is sensitive credential material, not a non-secret parameter.
Key ownership, decryption location, storage, transport, access control, rotation
and deletion must be resolved before implementing collection.
The agreed direction and unresolved controls are recorded in
[ADR 0006](decisions/0006-user-credential-provisioning.md). Existing local
encrypted framework files can be reused, but Git exclusion alone is not
multi-user isolation or authorization. The current prohibition remains until
that design explicitly supersedes it and ADR 0005 control C4.

Enforce authorization **server-side** for catalogue access, submissions, schedules,
cancellation, reservations, history, approvals, administration and every artifact
list/download. UI visibility is not an authorization control. Recheck execution
permissions at schedule firing/dispatch; record the requesting identity and policy
decision without leaking tokens. Define session/CSRF defenses and restrictive CORS
if cross-origin access is ever introduced.

Give workers separate, scoped machine identities, not user tokens or shared
device credentials. Choose approved mTLS or short-lived machine credentials,
enrollment, rotation, revocation and permitted capabilities. Bind each claim,
renewal, event and upload to the authenticated worker and active assignment.
Payload `worker_id`, UUIDs and lease IDs are identifiers, **not authentication**.

Use authenticated HTTPS across the VM boundary and HTTPS for browser access.
Specify trusted certificates, firewall paths and TLS termination through the
organization's approved process. Loopback HTTP is for local development only.

## Credentials and execution constraints

Device and traffic-generator credentials remain on the **Automation VM** under
framework/operations ownership. The platform must not collect or store them.
Worker-to-platform credentials are delivered through an approved secret mechanism,
never through jobs or artifacts.

**Never put credentials, tokens, or credential-bearing testbeds into job payloads,
fixtures, browser responses, logs or downloadable artifacts.** Do not upload
framework ZIPs wholesale without a reviewed sanitization policy: generated
testbeds, command output and archives may contain secrets. Sanitization must
occur before bytes leave the Automation VM; apply additional platform checks.

Jobs reference approved catalogue implementations, not arbitrary scripts,
shell commands, repository URLs or unrestricted filesystem paths. Validate the
testcase/vendor/OS/revision combination and non-secret runtime parameters against
an allowlisted catalogue. The current candidate permits only approved inventory
and parameter-set references, not arbitrary YAML or a free-form parameters map.
Identifiers and schema validation alone cannot prove approval or secrecy.

Requested revisions must refer to an approved installed/available framework
release; a SHA in a job is not permission to fetch or execute arbitrary code.
Worker-side testbeds are resolved locally and never serialized into the contract.
Do not treat process completion, exit code or `EXECUTED` as a passing verdict.
Restoration evidence must be separately recorded.

## Artifacts and logs

Authorize ownership for metadata, upload, download and retention operations.
Opaque artifact IDs are not access control. Use server-generated storage keys;
never trust a client filename as a path or a declared MIME type as the real
content. Verify upload size/checksum, quotas and content policy; reject unexpected
archives, traversal paths or decompression abuse before publication.

Treat HTML reports as **untrusted active content**. Never inject them into the
main UI, share the application's authenticated origin, or render them with
unsanitized `innerHTML`. Prefer download-only until a separate report origin
without application cookies, restrictive sandbox/CSP and a reviewed access model
are implemented. Attachment headers and `nosniff` alone do not provide isolation.

Apply structured logging with redaction of authorization headers, secrets, device
configuration and sensitive command output. Do not log full request payloads.
Prevent log injection and review framework logging/reporting and recursive ZIP
contents before enabling collection. No real credentials belong in negative
fixtures either; all fixtures here are synthetic.

Retention must be defined for events, audit records, reports, logs, archives and
backups. Choose owners, classification, access groups, encryption at rest,
retention/deletion periods, quotas and legal-hold behavior with organizational
input. Define how deletion and backups interact before claiming complete removal.

## Audit and execution safety

Record who requested/approved/cancelled work, target implementation/revision,
authorization decisions, claims, worker identities, lease changes, status/event
IDs, artifact publication/access, schedule changes and operator recovery. Use
server receipt timestamps alongside worker timestamps. Select tamper protection,
access policy and retention without storing secrets in audit payloads.

Deduplicate deliveries and reject conflicting identities/payloads. A stale or
lost lease does not prove a worker has stopped. Quarantine affected resources
until termination and safe cleanup are verified or an authorized operator
reconciles them. Neither a cancellation request nor confirmed termination proves
restoration. No automatic relaunch, retry or reservation release based solely
on expiry, a process exit, or a failed heartbeat.

## Production blockers and organizational decisions

| Blocker | Required decision/evidence |
| --- | --- |
| No user authentication/authorization | Approved corporate OIDC integration, server-side policy, session/CSRF design and access tests |
| No worker authentication or transport implementation | Enrollment/rotation/revocation, HTTPS path, ownership/fencing and abuse/rate limits |
| Candidate contract not verified | Both repositories validate real framework mappings, supported revisions, pyATS verdicts and cleanup evidence |
| No durable execution controls | Database/migrations, transactional claims, reservations, idempotency, cancellation, recovery and operator procedures |
| No safe artifact handling | Sanitization, isolation origin, authorization, quotas, retention, storage/backup and checksum validation |
| No operational production configuration | VM hardening, service identities, dependency updates, secret delivery, monitoring/audit, rollback and restore drills |

Deployment, identity, network, lab and data owners must resolve these decisions.
Do not substitute invented addresses, company IdP values, credentials or implied
approvals for that input.
