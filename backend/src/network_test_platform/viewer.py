from dataclasses import dataclass
from datetime import datetime
from typing import Literal
from urllib.parse import urlsplit
from uuid import UUID


@dataclass(frozen=True)
class ViewerTarget:
    execution_id: UUID
    attempt_id: UUID
    correlation_id: UUID
    archive_ref: UUID
    worker_id: str


@dataclass(frozen=True)
class ViewerRequest:
    request_id: UUID
    target: ViewerTarget
    created_at: datetime
    expires_at: datetime


@dataclass(frozen=True)
class ViewerStatus:
    request_id: UUID
    target: ViewerTarget
    state: Literal["starting", "ready", "failed", "expired", "stopped"]
    occurred_at: datetime
    expires_at: datetime | None = None
    url: str | None = None


def validate_viewer_url(
    url: str, *, allowed_host: str, allowed_ports: frozenset[int], allowed_scheme: str
) -> str:
    """Validate the root URL against explicit deployment settings without network access."""
    parsed = urlsplit(url)
    port = parsed.port
    host = parsed.hostname
    if (
        allowed_scheme not in {"http", "https"}
        or parsed.scheme != allowed_scheme
        or host is None
        or host != allowed_host
        or port is None
        or port not in allowed_ports
        or port == 0
    ):
        raise ValueError("Viewer URL is outside the configured origin policy.")

    authority = f"[{host}]" if ":" in host else host
    origin = f"{allowed_scheme}://{authority}:{port}"
    if url not in {origin, f"{origin}/"}:
        raise ValueError("Viewer URL must be a canonical root URL.")
    return url


def validate_ready_viewer(
    request: ViewerRequest,
    status: ViewerStatus,
    *,
    now: datetime,
    allowed_host: str,
    allowed_ports: frozenset[int],
    allowed_scheme: str,
) -> str:
    """Check a schema-validated status against a trusted request and assignment."""
    if status.request_id != request.request_id or status.target != request.target:
        raise ValueError("Viewer status does not match the request and assignment.")
    if status.state != "ready" or status.url is None or status.expires_at is None:
        raise ValueError("Viewer status does not contain a ready link and deadline.")

    timestamps = (
        request.created_at,
        request.expires_at,
        status.occurred_at,
        status.expires_at,
        now,
    )
    if any(timestamp.utcoffset() is None for timestamp in timestamps):
        raise ValueError("Viewer timestamps must be timezone-aware.")
    if not (
        request.created_at <= status.occurred_at <= now < status.expires_at <= request.expires_at
    ):
        raise ValueError("Viewer status falls outside the request or session deadline.")
    return validate_viewer_url(
        status.url,
        allowed_host=allowed_host,
        allowed_ports=allowed_ports,
        allowed_scheme=allowed_scheme,
    )
