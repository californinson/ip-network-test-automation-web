import json
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from threading import Event
from uuid import uuid4
from zipfile import ZipFile

import pytest
from fastapi.testclient import TestClient

from network_test_platform.demo import routes
from network_test_platform.main import app


def test_synthetic_runs_publish_separate_archives_for_passing_and_failing_testcases():
    expected_routes = {
        "synthetic-route-lookup": ("passed", "192.0.2.128/25"),
        "synthetic-missing-route": ("failed", "192.0.2.0/24"),
    }
    with TestClient(app) as client:
        catalogue = client.get("/api/demo/testcases")
        assert catalogue.status_code == 200
        assert {case["id"] for case in catalogue.json()} == expected_routes.keys()
        run_ids = []

        for testcase_id, (verdict, matched_route) in expected_routes.items():
            submission = client.post("/api/demo/runs", json={"testcase_id": testcase_id})
            assert submission.status_code == 202
            run_id = submission.json()["id"]
            assert submission.json() == {
                "id": run_id,
                "testcase_id": testcase_id,
                "status": "queued",
                "verdict": None,
                "archive_status": "pending",
            }
            run_ids.append(run_id)
            path = f"/api/demo/runs/{run_id}"
            assert client.get(path).json() == {
                "id": run_id,
                "testcase_id": testcase_id,
                "status": "completed",
                "verdict": verdict,
                "archive_status": "ready",
            }
            download = client.get(f"{path}/archive")
            assert download.status_code == 200
            assert download.headers["content-type"] == "application/zip"
            assert run_id in download.headers["content-disposition"]
            with ZipFile(BytesIO(download.content)) as archive:
                result = json.loads(archive.read("result.json"))
                assert result["run_id"] == run_id
                assert result["testcase_id"] == testcase_id
                assert result["verdict"] == verdict
                assert [check["passed"] for check in result["checks"]] == [
                    True,
                    verdict == "passed",
                    True,
                ]
                assert [check["matched_route"] for check in result["checks"]] == [
                    "192.0.2.0/24",
                    matched_route,
                    None,
                ]
                preview = client.get(f"{path}/archive/report")
                assert preview.status_code == 200
                assert preview.content == archive.read("report.txt")

        assert len(set(run_ids)) == 2


def test_synthetic_run_rejects_unknown_cases_and_missing_runs():
    with TestClient(app) as client:
        assert client.post("/api/demo/runs", json={"testcase_id": "unlisted"}).status_code == 404
        path = "/api/demo/runs/00000000-0000-0000-0000-000000000001"
        for suffix in ("", "/archive", "/archive/report"):
            assert client.get(f"{path}{suffix}").status_code == 404


@pytest.mark.parametrize(
    ("testcase_id", "verdict"),
    [("synthetic-route-lookup", "passed"), ("synthetic-missing-route", "failed")],
)
def test_archive_generation_failure_preserves_the_testcase_verdict(
    monkeypatch, testcase_id, verdict
):
    def fail(_result):
        raise OSError("Synthetic archive write failed")

    monkeypatch.setattr(routes, "generate_archive", fail)
    with TestClient(app) as client:
        submission = client.post("/api/demo/runs", json={"testcase_id": testcase_id})
        path = f"/api/demo/runs/{submission.json()['id']}"
        status = client.get(path).json()
        assert status["status"] == "completed"
        assert status["verdict"] == verdict
        assert status["archive_status"] == "unavailable"
        assert client.get(f"{path}/archive").status_code == 409
        assert client.get(f"{path}/archive/report").status_code == 409


def test_execution_error_can_have_a_ready_archive(monkeypatch):
    def fail(_run_id, _testcase_id):
        raise RuntimeError("Private exception details")

    monkeypatch.setattr(routes, "run_testcase", fail)
    with TestClient(app) as client:
        submission = client.post("/api/demo/runs", json={"testcase_id": "synthetic-route-lookup"})
        path = f"/api/demo/runs/{submission.json()['id']}"
        status = client.get(path).json()
        assert status["status"] == "failed"
        assert status["verdict"] == "errored"
        assert status["archive_status"] == "ready"
        preview = client.get(f"{path}/archive/report")
        assert preview.status_code == 200
        assert "Verdict: errored" in preview.text
        assert "Private exception details" not in preview.text


def test_failed_verdict_is_visible_before_archive_is_ready(monkeypatch):
    run_id = uuid4()
    started_packaging = Event()
    finish_packaging = Event()
    generate_archive = routes.generate_archive

    def wait_then_package(result):
        started_packaging.set()
        if not finish_packaging.wait(timeout=5):
            raise TimeoutError("Test did not release archive generation")
        return generate_archive(result)

    monkeypatch.setattr(routes, "uuid4", lambda: run_id)
    monkeypatch.setattr(routes, "generate_archive", wait_then_package)
    with TestClient(app) as client, ThreadPoolExecutor(max_workers=1) as pool:
        submission = pool.submit(
            client.post,
            "/api/demo/runs",
            json={
                "testcase_id": "synthetic-missing-route",
            },
        )
        try:
            assert started_packaging.wait(timeout=5)
            path = f"/api/demo/runs/{run_id}"
            assert client.get(path).json()["verdict"] == "failed"
            assert client.get(path).json()["archive_status"] == "pending"
            assert client.get(f"{path}/archive").status_code == 409
        finally:
            finish_packaging.set()
        assert submission.result(timeout=5).status_code == 202
        assert client.get(path).json()["archive_status"] == "ready"
