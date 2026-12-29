# Architecture

## Status and scope

The repository is a small runnable foundation: React UI, two read-only FastAPI
routes, tests, and an unverified versioned worker-contract candidate. PostgreSQL
is the intended persistent store, not an installed dependency or running service.
No queue, scheduler, authentication, worker endpoint, artifact store, or execution
engine is implemented.

The accepted boundaries are in [ADR 0001](decisions/0001-repository-and-deployment-boundaries.md),
communication/versioning in [ADR 0002](decisions/0002-worker-communication-and-contract-versioning.md),
and technology choices in [ADR 0003](decisions/0003-initial-technology-stack.md).
[Security](security.md) and [contract semantics](../contracts/README.md) are
authoritative for their respective concerns.

## Two repositories, two VMs

The following is the **intended deployment**, not provisioned infrastructure.
Dashed components/flows are planned; no VM addresses or identity-provider settings
are assumed.

```mermaid
flowchart LR
    browser["Corporate browser"]
    idp["Corporate OIDC / SSO (planned)"]
    subgraph platform["Platform VM - this repository"]
        web["Static React assets + HTTPS edge (planned serving)"]
        api["FastAPI API (liveness/version implemented)"]
        db[("PostgreSQL: executions, events, queue, audit (planned)")]
        scheduler["Scheduling / reconciliation (planned)"]
        artifacts["Artifact storage + authorized access (planned)"]
    end
    subgraph automation["Automation VM - framework repository"]
        worker["Worker / adapter (not implemented here)"]
        framework["Python / pyATS / vendor testcases"]
        credentials["Device credentials + local testbeds"]
    end
    lab["Lab devices / traffic generators"]
    browser -. "HTTPS assets and API only" .-> web
    web -. "/api reverse proxy" .-> api
    browser -. "Sign-in" .-> idp
    api -. "Validate identity / authorize" .-> idp
    api -.-> db
    scheduler -.-> db
    api -.-> artifacts
    worker -. "Initiates authenticated HTTPS: claim, renew, events, upload" .-> api
    worker --> framework
    credentials --> framework
    framework --> lab
```

The platform owns UI, user authorization, catalogued selections, input validation,
durable execution/attempt records, queueing, scheduling, reservations, audit
history, and artifact access. It never needs device credentials.

The framework repository
[`sky-uk/gnsp-ip-network-test-automation`](https://github.com/sky-uk/gnsp-ip-network-test-automation)
owns the execution worker/adapter, pyATS, vendor/OS-specific implementations,
YAML parameter handling, inventory/testbed generation, reports, archives,
JSON/CSV summaries, TestRail, and traffic-generator integrations. Historical source inspection and gaps are recorded in the
[contract/framework review](../contracts/contract-framework-review-2026-11-19.md);
interoperability remains unverified. No source copy or local checkout is required here.

The worker initiates platform connections. Platform responses to claims deliver
approved jobs over those connections. There is no general browser-to-worker/device
route, platform-initiated worker connection, or ad hoc platform SSH execution.

The sole beta exception to browser isolation is accepted
[ADR 0004](decisions/0004-pyats-log-viewer-access.md): the worker pulls a viewer
request, starts the viewer on its VM interface, and reports a verified URL which
the platform opens in a new browser window. No platform SSH is introduced.
The direct HTTP viewer does not inherit platform authentication; this is not
production-ready access control.

The agreed input UX is to fill or paste `params.yaml` and, where applicable,
`trafficgen.yaml` and `ai_params.yaml`. Accepted [ADR 0007](decisions/0007-runtime-input-snapshots.md)
defines immutable parameter-set and credential-free inventory references, exact
manifest/digest semantics, file-presence behavior and worker-local materialization.
This is an architecture decision, not an implemented upload or resolution flow.
Traffic-generator examples currently include inline credentials; their safe
worker-local resolution remains a compatibility blocker. Device, TestRail and
traffic-generator credentials are not platform-managed runtime inputs. ADR 0006
remains Proposed.
Archive artifacts are browsed/downloaded through the pyATS viewer. Provide
"Open results" per execution and a general "My results" list of the user's
authorized executions, each linked to its attempt's archive via worker evidence.
There is no arbitrary folder browser or combined all-archives viewer.
The platform displays universal-job `EXECUTED`/`ERROR`
execution summaries, never testcase pass/fail; actual verdicts belong in the
native pyATS viewer. These are requirements, not implemented UI features.

## Current development topology and HTTP surface

Vite listens on `127.0.0.1:5173`, proxies `/api` to FastAPI on
`127.0.0.1:8000`, and serves the React development app. The browser uses relative
API paths; no wildcard CORS is enabled. Both processes are local by default.

| Route | Implemented meaning |
| --- | --- |
| `GET /api/health/live` | `{"status":"alive"}`; API process liveness only |
| `GET /api/version` | Package version, foundation stage, candidate worker contract, integration unverified |
| `GET /api/openapi.json`, `GET /api/docs` | FastAPI-generated HTTP specification and interactive documentation |
| `GET /api/demo/testcases`, `POST /api/demo/runs` | List and start the local synthetic testcase |
| `GET /api/demo/runs/{run_id}` | Process-local demo status |
| `GET /api/demo/runs/{run_id}/archive`, `GET /api/demo/runs/{run_id}/archive/report` | Download the demo ZIP or read its plain-text report |

The UI checks liveness and version once on mount, with a five-second timeout.
Both must return valid expected data to display connected. Network/HTTP/JSON
errors and incompatible responses produce an explicit error. Reloading checks
again; this is not continuous monitoring.

OpenAPI describes only implemented platform routes. Draft 2020-12 JSON Schemas
describe **planned worker messages**, not claim/heartbeat/upload endpoints or
a transport protocol that already exists.

The synthetic demo executes an in-process route lookup against fixed data and
generates a ZIP for its run ID. Demo state is bounded and clears at API restart.
The demo uses a separate HTTP surface from the proposed worker messages.

## Intended job, event, and artifact flow

1. An authenticated user selects an approved testcase implementation using a
   catalogue revision plus testcase/vendor/OS context, and validated non-secret
   runtime inputs. The API authorizes the operation and records a platform
   execution, attempt, correlation ID, and immutable requested framework revision.
2. The platform durably queues an authorized attempt after reservation/safety
   checks. One-time/recurring schedules will produce ordinary durable executions,
   not invoke a worker directly or bypass authorization.
3. An authenticated worker claims eligible work and obtains an exclusive,
   renewable lease. It validates contract support, catalogue/input references,
   approved framework revision, and environment capabilities before any lab action.
4. The worker resolves credential-bearing material **only on the Automation VM**
   and invokes existing framework interfaces. Its durable local journal must
   prevent duplicate deliveries from starting a second process.
5. Worker status snapshots carry execution/attempt association, event identity,
   lease/worker identity, sequence, and timestamps. The platform validates
   ownership, deduplicates, persists events, and derives history without letting
   delayed messages regress current state.
6. The worker sanitizes artifacts before upload. The platform will verify
   ownership, actual bytes/size/checksum and content policy, persist metadata,
   and authorize every list/download. Browsers access only platform-mediated
   artifacts. HTML reports need an isolated serving origin, not UI injection.
7. Recovery reconciles durable records and worker evidence. Loss of contact
   produces uncertainty, not automatic success, safe cleanup, retry, or resource
   release. See the [lease and cancellation rules](../contracts/README.md).

Lifecycle, pyATS verdict, restoration outcome, report generation, and publishing
are separate. The framework's `EXECUTED` summary is **not PASSED**. Neither exit
code nor process completion can establish the test verdict.

## Durable ownership and unresolved implementation details

| Concern | Ownership and current decision |
| --- | --- |
| Persistent records | PostgreSQL on the platform side is agreed. ORM, migrations, schema, backup/restore and HA approach remain undecided. |
| Durable queue | Platform responsibility. A PostgreSQL-backed queue with transactional claims is a **proposal**, not an implemented/agreed algorithm. Choose locking, fairness, lease fencing and reconciliation in an ADR. No additional broker is introduced. |
| Scheduling | Platform responsibility. Scheduler/library, timezones/DST, misfires, duplicate suppression, overlapping recurrence and authorization rechecks need decisions. No in-memory scheduler is a durable substitute. |
| Resource reservations | Platform owns durable allocation policy; worker enforces execution safety. Resource catalogue, external lab users, reservation conflict rules, quarantine and manual recovery need joint agreement. Expired leases do not free reservations. |
| Recovery | Platform history plus worker journal and operator reconciliation. Attempt IDs cannot be recycled. No automatic retry of potentially disruptive lab actions. |
| Artifacts | Platform controls storage metadata/access/retention. Local disk versus an approved object store, quotas, serving isolation, and backup policy remain open. No storage infrastructure is provisioned. |
| Deployment | One Platform VM and one Automation VM are agreed. OS baseline, containers versus managed processes, HTTPS edge, rollout/rollback, monitoring and secrets delivery remain open. No Kubernetes or microservices. |

## Production frontend serving

`npm run build` produces `frontend/dist/` static assets. Production must serve
those assets through an approved HTTPS web server/reverse proxy, route `/api`
to the backend, and configure SPA fallback without masking API errors as HTML.
Caching, CSP, secure headers, identity/session integration and process supervision
need deployment decisions. `BACKEND_PROXY_TARGET` configures only Vite's local
development/preview proxy; it is not embedded in built assets.

The Vite development server and `vite preview` are **not production servers**.
The backend does not currently mount or serve frontend assets. No production
deployment configuration is claimed as complete.

## Trust boundaries

Treat browser input, worker messages, filenames, MIME types, and report contents
as untrusted. Authentication does not grant blanket execution or artifact access.
Validate contract shape **and** business authorization/ownership independently.
The Automation VM is privileged toward the lab and must remain isolated from
browsers. Device secrets remain there; platform identities and user/worker
authorization are distinct. See [production blockers](security.md).
