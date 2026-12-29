from importlib.metadata import version

import pytest
from fastapi.testclient import TestClient

from network_test_platform.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_liveness_is_not_readiness(client):
    response = client.get("/api/health/live")
    assert response.status_code == 200
    assert response.json() == {"status": "alive"}


def test_version_describes_actual_platform_and_candidate_contract(client):
    response = client.get("/api/version")
    assert response.status_code == 200
    assert response.json() == {
        "platform_version": version("network-test-platform"),
        "stage": "foundation",
        "worker_contract_version": "1.0",
        "worker_contract_status": "candidate",
        "worker_integration_verified": False,
    }


def test_openapi_only_advertises_implemented_routes(client):
    response = client.get("/api/openapi.json")
    assert response.status_code == 200
    document = response.json()
    assert document["info"]["version"] == version("network-test-platform")
    assert {path: set(methods) for path, methods in document["paths"].items()} == {
        "/api/health/live": {"get"},
        "/api/version": {"get"},
        "/api/demo/testcases": {"get"},
        "/api/demo/runs": {"post"},
        "/api/demo/runs/{run_id}": {"get"},
        "/api/demo/runs/{run_id}/archive": {"get"},
        "/api/demo/runs/{run_id}/archive/report": {"get"},
    }
    assert client.get("/api/docs").status_code == 200


@pytest.mark.parametrize(
    "path", ["/api/executions", "/api/schedules", "/api/worker/claim", "/api/artifacts"]
)
def test_unimplemented_business_routes_do_not_return_success(client, path):
    assert client.get(path).status_code == 404
    assert client.post(path, json={}).status_code == 404
