# Network Test Automation Web Platform

Run a synthetic routing testcase from the browser, follow its status, and open
its generated result archive. The demo runs locally with fixed inputs and keeps
a bounded set of runs in memory until the backend restarts.

## Run locally

Use Python **3.12**, **uv 0.13.9**, and Node.js **24.22.3** with its bundled npm.
Run these commands from the repository root in separate terminals.

**API**

```sh
cd backend
uv sync --frozen
uv run --frozen uvicorn network_test_platform.main:app --host 127.0.0.1 --port 8000 --reload
```

**Web app**

```sh
cd frontend
npm ci
npm run dev
```

At [localhost:5173](http://127.0.0.1:5173), choose **Route lookup**, click
**Start run**, and wait for the archive to show **Ready**. **Open results**
previews `report.txt` from that run’s ZIP. **Download ZIP** saves the report
and `result.json`. Choose **Route lookup with a missing route** to see a
failed testcase whose archive still opens. The
[local API docs](http://127.0.0.1:5173/api/docs) list the
implemented routes. Use the [development guide](docs/development.md) for VM
setup, toolchain installation, and CI commands.

## Framework pilot

An opt-in pilot queues one approved testcase for a worker running under the
engineer’s Automation VM account. The web app stores execution state and
archive identity and can request the native viewer when enabled.
[Setup, worker protocol, and Copilot prompts](docs/features/framework-pilot.md)

## Find the code

| Path | Responsibility |
| --- | --- |
| [frontend/src/App.tsx](frontend/src/App.tsx) | App shell and API connectivity |
| [frontend/src/features/demo](frontend/src/features/demo) | Testcase selection, run status, result preview and UI tests |
| [backend/src/network_test_platform/main.py](backend/src/network_test_platform/main.py) | FastAPI entry point |
| [backend/src/network_test_platform/demo](backend/src/network_test_platform/demo) | Demo endpoints, synthetic testcase and ZIP generation |
| [backend/tests](backend/tests) | API and viewer validation tests |
| [contracts](contracts/README.md) and [tests/contract](tests/contract) | Candidate worker messages and offline fixtures |

## Platform and framework

The web platform owns the browser UI and platform API. The separate automation
framework owns the worker adapter, pyATS execution, lab credentials, and final
archive association. The local demo uses generated data. Worker contract 1.0 is a
candidate awaiting joint verification. [Architecture](docs/architecture.md) ·
[Decisions](docs/decisions/README.md)

Production authentication and authorization remain open. The local commands bind
to loopback. [Security requirements](docs/security.md)

Start project work with the [current checkpoint](docs/next-steps.md) and
[repository instructions](AGENTS.md). For PyCharm, see the
[Copilot guide](docs/copilot-workflow.md).
