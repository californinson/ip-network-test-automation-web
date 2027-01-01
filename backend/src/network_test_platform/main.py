from importlib.metadata import version
from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel

from network_test_platform.demo.routes import router as demo_router
from network_test_platform.pilot.models import load_settings
from network_test_platform.pilot.routes import build_router

PLATFORM_VERSION = version("network-test-platform")

app = FastAPI(
    title="Network Test Automation Web Platform",
    version=PLATFORM_VERSION,
    docs_url="/api/docs",
    redoc_url=None,
    openapi_url="/api/openapi.json",
)
app.include_router(demo_router)
pilot_settings = load_settings()
if pilot_settings is not None:
    app.include_router(build_router(*pilot_settings))


class Liveness(BaseModel):
    status: Literal["alive"] = "alive"


class PlatformVersion(BaseModel):
    platform_version: str
    stage: Literal["foundation"] = "foundation"
    worker_contract_version: Literal["1.0"] = "1.0"
    worker_contract_status: Literal["candidate"] = "candidate"
    worker_integration_verified: Literal[False] = False


@app.get("/api/health/live", response_model=Liveness)
def liveness() -> Liveness:
    """Process liveness only; does not check the database, workers, or lab."""
    return Liveness()


@app.get("/api/version", response_model=PlatformVersion)
def platform_version() -> PlatformVersion:
    """Platform package version and unverified worker-contract candidate."""
    return PlatformVersion(platform_version=PLATFORM_VERSION)
