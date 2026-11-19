# 0003: Initial technology stack

**Status:** Accepted (stack; persistence/queue/deployment implementation undecided)

**Date:** 2026-11-19

## Context

The first increment must be runnable, testable and understandable without lab
access. It should establish independent frontend/backend dependencies and a
versioned integration boundary, not prematurely implement a complete platform.

## Decision

Use React, TypeScript and Vite for the frontend; FastAPI on Python 3.12 for the
backend; PostgreSQL for intended persistence; JSON Schema Draft 2020-12 for
messages; pytest and jsonschema for API/contract tests. Use Vitest and Testing
Library for frontend connectivity states, Ruff/mypy for Python checks, and
ESLint/TypeScript for frontend checks.

Use uv with `backend/uv.lock` and npm with `frontend/package-lock.json`. Lockfiles
are package-manager-generated and consumed in frozen/clean-install mode. Pin
development toolchains in `.python-version`, `.nvmrc`, and documented uv version.
TypeScript 6.0 is deliberately selected instead of the current 7.x major because
the selected typescript-eslint release supports TypeScript below 6.1.
The installed Starlette release uses `httpx2` for its maintained test client.

Implement only liveness/version HTTP routes and a UI that checks them. Add
schemas, offline tests, documentation and check-only CI. PostgreSQL clients,
ORM/migrations, worker APIs, authentication, queue and scheduling packages are
not installed merely to reserve a future choice.

## Alternatives

Server-rendered UI, other backend frameworks or a different database would be
reasonable in other contexts but are outside the agreed stack. A mock business
API would obscure implementation status. Kubernetes, microservices or an extra
message broker would add unnecessary infrastructure to this foundation.

## Consequences

Two development processes and separate dependency updates are required.
Production serves static Vite build output through an approved HTTPS edge,
not a Vite server. Local checks need no database or lab.

A PostgreSQL-backed queue is a **proposal**, not a selected queue implementation.
ORM, migration tool, scheduler, deployment packaging, identity/session library,
artifact storage and operational limits require subsequent decisions.
