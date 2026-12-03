# ip-network-test-automation-web

The **Network Test Automation Web Platform** is an internal UI and control plane
for selecting network testcases, viewing execution progress/results and artifacts,
and scheduling one-time or recurring executions. Saved profiles, reservations,
notifications, approvals, comparisons, and TestRail integration are later work.

## What exists today

This is a runnable **foundation**, not an execution service:

| Implemented | Planned, not implemented |
| --- | --- |
| React UI with real API connectivity, loading, timeout, and error states | Execution, scheduling, queue, permissions, history |
| FastAPI `GET /api/health/live` and `GET /api/version` | PostgreSQL persistence, authentication, worker interfaces |
| Candidate JSON Schemas, pure viewer validation helpers and synthetic offline tests | Lab connectivity, artifact upload/download, TestRail |
| Frontend/backend checks and CI | Production deployment and integration compatibility |

Liveness means only that the API process responds. It does **not** establish
database, worker, or lab readiness. There are no fake execution results or
success-returning business placeholders.

**Production authentication is absent and is a production blocker.** The
Quick start commands bind to loopback. For browser testing by IP, see
[Test on the Ubuntu VM](#test-on-the-ubuntu-vm); do not expose this scaffold as
a production service.

## Repository boundary

This repository owns the frontend, platform API, eventual database, scheduling,
queue, permissions, history, artifact access, and platform deployment configuration
on the **Platform VM**.

The separate [`sky-uk/gnsp-ip-network-test-automation`](https://github.com/sky-uk/gnsp-ip-network-test-automation)
repository owns the worker/adapter, pyATS execution, vendor-specific tests,
inventory/testbeds, reports, and lab/device credentials on the **Automation VM**.
No framework code or worker implementation is copied here. Workers will initiate
authenticated connections to the platform. Browsers never contact devices; the
sole planned beta exception for direct Automation VM access is the pyATS viewer
under [ADR 0004](docs/decisions/0004-pyats-log-viewer-access.md) and conditional
[ADR 0005](docs/decisions/0005-accepted-risk-beta-lab-viewer.md). No platform SSH.

The repositories release independently. Contract **1.0 is an unverified candidate**,
not evidence of compatibility with the framework. Historical source comparisons
and unresolved mappings are recorded in the [contract review](contracts/contract-framework-review-2026-11-19.md)
and [contract documentation](contracts/README.md).

## Quick start

Prerequisites: Python **3.12**, **uv 0.13.9**, and Node.js **24.22.3** with its
bundled npm (see `.python-version` and `.nvmrc`). Dependencies are separate:
`backend/uv.lock` and `frontend/package-lock.json`. PostgreSQL, worker software,
lab access, and credentials are **not needed** for this increment.

From the repository root, in terminal 1:

```sh
cd backend
uv sync --frozen
uv run --frozen uvicorn network_test_platform.main:app --host 127.0.0.1 --port 8000 --reload
```

In terminal 2, starting from the repository root:

```sh
cd frontend
npm ci
npm run dev
```

Open <http://127.0.0.1:5173>. Vite proxies `/api` to the local backend. The UI
checks the real liveness and version endpoints on page load; stop the backend
and reload to see the explicit error state.

```sh
curl --fail http://127.0.0.1:8000/api/health/live
curl --fail http://127.0.0.1:8000/api/version
```

Generated OpenAPI: <http://127.0.0.1:8000/api/openapi.json>;
interactive documentation: <http://127.0.0.1:8000/api/docs>.
Only implemented HTTP routes appear there; worker schemas are separate.

## Test on the Ubuntu VM

Develop on your workstation, sync the repository to the VM, then open the app in
your workstation browser using the VM's IP address.

**1. One-time tool install on the VM** (from the repository root):

```sh
curl -LsSf https://astral.sh/uv/0.13.9/install.sh | sh
nvm install   # reads .nvmrc; or install Node.js 24.22.3 another way
```

`uv sync` downloads Python 3.12 automatically if the VM does not have it.

**2. Install dependencies on the VM** after each sync that changes a lockfile:

```sh
cd backend && uv sync --frozen && cd ..
cd frontend && npm ci && cd ..
```

**3. Start the services on the VM**, in two SSH sessions (or `tmux`).
Terminal 1, from the repository root. The backend stays private to the VM:

```sh
cd backend
uv run --frozen uvicorn network_test_platform.main:app --host 127.0.0.1 --port 8000
```

Terminal 2, from the repository root. The frontend listens on the VM's IP:

```sh
cd frontend
npm run dev -- --host 0.0.0.0
```

**4. Open in your workstation browser:**

- App: `http://<vm-ip>:5173`
- API documentation: `http://<vm-ip>:5173/api/docs`

Vite forwards `/api` to the backend, so only port **5173** must be reachable.
To test the production build instead, run `npm run build` then
`npm run preview -- --host 0.0.0.0` and use port **4173**.

Use the VM's IP address. A DNS name is rejected (HTTP 403) until it is added to
`server.allowedHosts` (and `preview.allowedHosts`) in `frontend/vite.config.ts`.

**There is no login yet.** Anyone who can reach the port can use the app. If the
VM has a firewall enabled, allow only your workstation:

```sh
sudo ufw allow from <workstation-ip> to any port 5173 proto tcp
```

Do not use real credentials, lab data, or worker connections on this VM. This is
a test setup, not a production deployment.

## Repository map and authoritative documents

| Path | Responsibility |
| --- | --- |
| `frontend/` | React/TypeScript/Vite application and connectivity tests |
| `backend/` | Python 3.12 FastAPI application and API tests |
| [`contracts/`](contracts/README.md), `tests/contract/` | Versioned candidate messages, synthetic fixtures, offline validation |
| [`docs/architecture.md`](docs/architecture.md) | Components, two-VM boundaries, planned data flow and open decisions |
| [`docs/security.md`](docs/security.md) | Security requirements, production blockers, organizational decisions |
| [`docs/development.md`](docs/development.md) | Exact setup, configuration, lint, type-check, test, and build commands |
| [`docs/decisions/`](docs/decisions/README.md) | Accepted architectural decisions versus proposed implementation details |
| [`.github/copilot-instructions.md`](.github/copilot-instructions.md) | Repository-wide contributor guardrails |
| [`docs/next-steps.md`](docs/next-steps.md) | Active development checkpoint and blockers |
| [`docs/copilot-workflow.md`](docs/copilot-workflow.md), `.github/prompts/` | Repeatable development and handoff workflows |
| [`docs/session-log/`](docs/session-log/README.md) | Historical development sessions |
| `.github/workflows/ci.yml` | The documented checks only; no deployment or secrets |

For every new development chat, start with [the active checkpoint](docs/next-steps.md)
and the [resume-session prompt](.github/prompts/resume-session.prompt.md).

The smallest next milestone is a joint, synthetic contract-verification exercise
with the framework maintainers, resolving testcase discovery and verdict/cleanup
mapping before adding dispatch. Platform persistence and queue semantics need
their own decisions; no real lab execution should precede those safety controls.
