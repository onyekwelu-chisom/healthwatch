import time
from dataclasses import dataclass
from datetime import datetime, timezone

import httpx

from healthwatch.config import Target


@dataclass
class CheckResult:
    name: str
    url: str
    timestamp: str
    status_code: int | None
    latency_ms: float | None
    ok: bool
    error: str | None


def check(target: Target) -> CheckResult:
    """Visit one URL and report what happened. Never crashes."""
    timestamp = datetime.now(timezone.utc).isoformat()
    start = time.perf_counter()

    try:
        response = httpx.get(
            target.url, timeout=target.timeout, follow_redirects=True
        )
    except httpx.TimeoutException:
        return CheckResult(
            name=target.name,
            url=target.url,
            timestamp=timestamp,
            status_code=None,
            latency_ms=None,
            ok=False,
            error=f"Timed out after {target.timeout}s",
        )
    except httpx.RequestError as e:
        return CheckResult(
            name=target.name,
            url=target.url,
            timestamp=timestamp,
            status_code=None,
            latency_ms=None,
            ok=False,
            error=str(e),
        )

    latency_ms = round((time.perf_counter() - start) * 1000, 1)

    return CheckResult(
        name=target.name,
        url=target.url,
        timestamp=timestamp,
        status_code=response.status_code,
        latency_ms=latency_ms,
        ok=200 <= response.status_code < 300,
        error=None,
    )