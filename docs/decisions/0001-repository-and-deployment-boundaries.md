# 0001: Repository and deployment boundaries

**Status:** Accepted (architecture; deployment not provisioned)

**Date:** 2026-11-19

**Partially superseded:** [ADR 0004](0004-pyats-log-viewer-access.md) permits
direct browser access to the worker-started pyATS viewer for beta only.
All other repository, credential and execution boundaries remain unchanged.

## Context

An existing Python/pyATS framework already executes vendor-specific tests and
interacts with lab devices and traffic generators. The new web platform needs
user-facing control, history, scheduling and access policy without duplicating
that framework or exposing lab credentials.

## Decision

Use two independently released repositories and two VMs:

- This repository / Platform VM: frontend, API, database, scheduling, durable
  execution queue, authorization, history, artifact access and platform
  deployment configuration.
- `sky-uk/gnsp-ip-network-test-automation` / Automation VM: worker/adapter,
  framework, testcases, lab connectivity, device credentials and local testbeds.

No worker implementation, pyATS integration, copied vendor tests, device
credentials or ad hoc SSH executor belongs in this repository. Browsers access
only the platform. This increment does not provision infrastructure.

## Alternatives

A single repository/VM would couple releases and enlarge the lab credential
trust boundary. Copying framework code into a platform runner would create two
execution implementations. Direct browser-to-worker access would expose the
privileged automation surface. These alternatives are rejected.

## Consequences

Cross-repository compatibility must be explicit, jointly verified, and preserved
across independent releases. Integration assumptions cannot be treated as facts.
Operations will need deployment ownership, secure network paths and coordinated
incident recovery for two VMs.

Containerization versus managed processes, HTTPS edge, database/backup topology,
artifact storage and monitoring are **open**, not accepted details of this ADR.
