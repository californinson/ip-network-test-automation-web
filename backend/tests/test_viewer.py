from dataclasses import replace
from datetime import datetime
from uuid import UUID

import pytest

from network_test_platform.viewer import (
    ViewerRequest,
    ViewerStatus,
    ViewerTarget,
    validate_ready_viewer,
    validate_viewer_url,
)

HOST = "viewer.example.invalid"
URL = f"http://{HOST}:8080/"
POLICY = {"allowed_host": HOST, "allowed_ports": frozenset({8080}), "allowed_scheme": "http"}
NOW = datetime.fromisoformat("2026-01-01T10:01:02Z")
IDENTITY = UUID("77777777-7777-4777-8777-777777777777")
OTHER_IDENTITY = UUID("88888888-8888-4888-8888-888888888888")


@pytest.fixture
def ready_viewer():
    target = ViewerTarget(IDENTITY, IDENTITY, IDENTITY, IDENTITY, "synthetic-worker")
    request = ViewerRequest(
        IDENTITY,
        target,
        datetime.fromisoformat("2026-01-01T10:00:00Z"),
        datetime.fromisoformat("2026-01-01T10:06:00Z"),
    )
    status = ViewerStatus(
        IDENTITY,
        target,
        "ready",
        datetime.fromisoformat("2026-01-01T10:01:01Z"),
        datetime.fromisoformat("2026-01-01T10:05:00Z"),
        URL,
    )
    return request, status


@pytest.mark.parametrize("suffix", ["", "/"])
def test_viewer_accepts_configured_root_url(suffix):
    url = f"http://{HOST}:8080{suffix}"
    assert validate_viewer_url(url, **POLICY) == url


@pytest.mark.parametrize(
    "url",
    [
        f"https://{HOST}:8080/",
        "http://other.example.invalid:8080/",
        f"http://{HOST}:8081/",
        f"http://{HOST}/",
        f"http://{HOST}:8080/archive",
        f"http://{HOST}:8080/?example=1",
        f"http://{HOST}:8080/#example",
    ],
)
def test_viewer_rejects_urls_outside_policy(url):
    with pytest.raises(ValueError):
        validate_viewer_url(url, **POLICY)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("execution_id", OTHER_IDENTITY),
        ("attempt_id", OTHER_IDENTITY),
        ("correlation_id", OTHER_IDENTITY),
        ("archive_ref", OTHER_IDENTITY),
        ("worker_id", "other-worker"),
    ],
)
def test_viewer_requires_exact_assignment(ready_viewer, field, value):
    request, status = ready_viewer
    changed = replace(status, target=replace(status.target, **{field: value}))
    with pytest.raises(ValueError):
        validate_ready_viewer(request, changed, now=NOW, **POLICY)


@pytest.mark.parametrize(
    "changes",
    [
        {"request_id": OTHER_IDENTITY},
        {"state": "starting"},
        {"url": None},
        {"expires_at": None},
        {"occurred_at": datetime.fromisoformat("2026-01-01T09:59:59Z")},
        {"occurred_at": datetime.fromisoformat("2026-01-01T10:01:03Z")},
        {"occurred_at": NOW.replace(tzinfo=None)},
        {"expires_at": NOW},
        {"expires_at": datetime.fromisoformat("2026-01-01T10:06:01Z")},
    ],
)
def test_viewer_rejects_unusable_status(ready_viewer, changes):
    request, status = ready_viewer
    with pytest.raises(ValueError):
        validate_ready_viewer(request, replace(status, **changes), now=NOW, **POLICY)
