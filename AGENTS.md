# Working in this repository

1. Read [the current checkpoint](docs/next-steps.md) and check Git status before editing. The working tree may contain user changes or files from a previous task.
2. Use [the development guide](docs/development.md) for setup and CI commands. Run the relevant checks and record the results in the checkpoint. Put historical evidence in the [session log](docs/session-log/README.md).
3. Keep the requested change focused. Preserve existing work and IDE settings. Ask before staging, committing, stashing, resetting, pushing, deploying, contacting company services, or modifying the framework repository.

## Where changes belong

- `backend/src/network_test_platform/` contains the FastAPI app, pure viewer validation, and local synthetic demo. Keep the demo routes in `demo/routes.py` and the testcase and ZIP generation in `demo/route_lookup.py`.
- `frontend/src/features/demo/` contains the demo screens, API calls and tests. The app shell owns the backend liveness/version check. Keep browser requests relative to `/api`.
- `contracts/v1/` contains the candidate worker schemas. `tests/contract/` contains offline tests and synthetic fixtures. Resolve references locally. Flag candidate wire changes and preserve published versions.
- The separate automation framework owns pyATS, the worker adapter, testcase and device execution, and final archive association. The web platform owns user-facing controls and access to results. Read the relevant [architecture decisions](docs/decisions/README.md) before changing these boundaries.

## Execution and data boundaries

- Use fixture data in the local demo. Keep credentials, generated testbeds, lab archives and local environment files out of the platform repository. The demo ZIP comes from its own run and contains synthetic data.
- Real jobs require approved testcase and input references. The worker initiates connections to the platform. Keep platform SSH and arbitrary script or path execution outside the design.
- Keep lifecycle, verdict, cleanup and publishing independent. Treat liveness as a process check. Require an exact attempt-to-archive association before viewer work. The beta viewer has separate [approval conditions](docs/decisions/0005-accepted-risk-beta-lab-viewer.md).
- Treat contract compatibility as unverified until both exact repository revisions pass joint verification. Keep live lab work outside local development and CI.
