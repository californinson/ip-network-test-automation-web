"""Local synthetic execution demo with process-local results."""

import logging
from dataclasses import dataclass
from io import BytesIO
from threading import Lock
from typing import Literal
from uuid import UUID, uuid4
from zipfile import ZipFile

from fastapi import APIRouter, BackgroundTasks, HTTPException, Response
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, ConfigDict, Field

from network_test_platform.demo.route_lookup import (
    TESTCASES,
    Result,
    Testcase,
    generate_archive,
    run_testcase,
)

router = APIRouter(prefix="/api/demo", tags=["Synthetic demo"])
logger = logging.getLogger(__name__)
MAX_RUNS = 32


class StartRun(BaseModel):
    model_config = ConfigDict(extra="forbid")
    testcase_id: str


class RunStatus(BaseModel):
    id: UUID
    testcase_id: str
    status: Literal["queued", "running", "completed", "failed"] = Field(
        description="Execution lifecycle. A completed run can have a failed testcase verdict."
    )
    verdict: Literal["passed", "failed", "errored"] | None = Field(
        description="Testcase result, or null until known. Archive errors do not change it."
    )
    archive_status: Literal["pending", "ready", "unavailable"] = Field(
        description="Availability of this run's archive, independent of status and verdict."
    )


@dataclass(frozen=True)
class Run:
    status: RunStatus
    archive: bytes | None = None


_runs: dict[UUID, Run] = {}
_lock = Lock()


def _get_run(run_id: UUID) -> Run:
    with _lock:
        run = _runs.get(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Demo run was not found.")
    return run


def _execute(submission: RunStatus) -> None:
    run_id = submission.id
    testcase_id = submission.testcase_id
    with _lock:
        _runs[run_id] = Run(submission.model_copy(update={"status": "running"}))
    try:
        result = run_testcase(run_id, testcase_id)
    except Exception:
        logger.exception("Synthetic testcase errored for run %s", run_id)
        result = Result(run_id=run_id, testcase_id=testcase_id, verdict="errored", checks=[])

    status = RunStatus(
        id=run_id,
        testcase_id=testcase_id,
        status="failed" if result.verdict == "errored" else "completed",
        verdict=result.verdict,
        archive_status="pending",
    )
    with _lock:
        _runs[run_id] = Run(status)
    try:
        archive = generate_archive(result)
    except Exception:
        logger.exception("Could not generate the synthetic archive for run %s", run_id)
        finished = Run(status.model_copy(update={"archive_status": "unavailable"}))
    else:
        finished = Run(status.model_copy(update={"archive_status": "ready"}), archive)
    with _lock:
        _runs[run_id] = finished


@router.get("/testcases")
def list_testcases() -> list[Testcase]:
    return list(TESTCASES.values())


@router.post("/runs", status_code=202)
def start_run(request: StartRun, background_tasks: BackgroundTasks) -> RunStatus:
    if request.testcase_id not in TESTCASES:
        raise HTTPException(status_code=404, detail="Synthetic testcase was not found.")
    status = RunStatus(
        id=uuid4(),
        testcase_id=request.testcase_id,
        status="queued",
        verdict=None,
        archive_status="pending",
    )
    with _lock:
        if len(_runs) >= MAX_RUNS:
            oldest_finished = next(
                (
                    run_id
                    for run_id, run in _runs.items()
                    if run.status.archive_status in {"ready", "unavailable"}
                ),
                None,
            )
            if oldest_finished is None:
                raise HTTPException(status_code=503, detail="The synthetic demo is busy.")
            del _runs[oldest_finished]
        _runs[status.id] = Run(status)
    background_tasks.add_task(_execute, status)
    return status


@router.get("/runs/{run_id}")
def get_status(run_id: UUID) -> RunStatus:
    return _get_run(run_id).status


def _archive_bytes(run_id: UUID) -> bytes:
    archive = _get_run(run_id).archive
    if archive is None:
        raise HTTPException(status_code=409, detail="This run has no result archive.")
    return archive


@router.get("/runs/{run_id}/archive", response_class=Response)
def download_archive(run_id: UUID) -> Response:
    return Response(
        content=_archive_bytes(run_id),
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="synthetic-result-{run_id}.zip"'},
    )


@router.get("/runs/{run_id}/archive/report", response_class=PlainTextResponse)
def open_report(run_id: UUID) -> str:
    with ZipFile(BytesIO(_archive_bytes(run_id))) as archive:
        return archive.read("report.txt").decode("utf-8")
