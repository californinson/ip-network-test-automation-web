import json
from io import BytesIO
from zipfile import ZipFile

from fastapi.testclient import TestClient

from network_test_platform.demo import routes
from network_test_platform.main import app


def test_synthetic_run_publishes_separate_archives():
    with TestClient(app) as client:
        catalogue = client.get("/api/demo/testcases")
        assert catalogue.status_code == 200
        [testcase] = catalogue.json()
        run_ids = []

        for _ in range(2):
            submission = client.post("/api/demo/runs", json={"testcase_id": testcase["id"]})
            assert submission.status_code == 202
            assert submission.json()["status"] == "queued"
            run_id = submission.json()["id"]
            run_ids.append(run_id)
            path = f"/api/demo/runs/{run_id}"
            assert client.get(path).json() == {
                "id": run_id,
                "testcase_id": testcase["id"],
                "status": "completed",
            }
            download = client.get(f"{path}/archive")
            assert download.status_code == 200
            assert download.headers["content-type"] == "application/zip"
            assert run_id in download.headers["content-disposition"]
            with ZipFile(BytesIO(download.content)) as archive:
                result = json.loads(archive.read("result.json"))
                assert result["run_id"] == run_id
                assert result["testcase_id"] == testcase["id"]
                assert all(check["passed"] for check in result["checks"])
                assert [check["matched_route"] for check in result["checks"]] == [
                    "192.0.2.0/24",
                    "192.0.2.128/25",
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


def test_archive_generation_failure_does_not_publish_a_result(monkeypatch):
    def fail(_run_id):
        raise OSError("Synthetic archive write failed")

    monkeypatch.setattr(routes, "generate_archive", fail)
    with TestClient(app) as client:
        submission = client.post("/api/demo/runs", json={"testcase_id": routes.TESTCASE.id})
        path = f"/api/demo/runs/{submission.json()['id']}"
        assert client.get(path).json()["status"] == "failed"
        assert client.get(f"{path}/archive").status_code == 409
        assert client.get(f"{path}/archive/report").status_code == 409
