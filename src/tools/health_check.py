"""Health Check tool — check if a URL endpoint is reachable.

Works without any credentials. Simple HTTP HEAD/GET check.
"""

from __future__ import annotations

import time

import httpx

from logging_config import get_logger
from schemas import HealthCheckInput, ToolResponse

log = get_logger("tools.health_check")


async def health_check(inp: HealthCheckInput) -> ToolResponse:
    """Check if a URL is reachable and returns the expected status."""
    start = time.perf_counter()

    try:
        async with httpx.AsyncClient(timeout=inp.timeout_seconds, follow_redirects=True) as client:
            resp = await client.get(inp.url, headers={"User-Agent": "ee-mcp-server/0.1"})

        is_healthy = resp.status_code == inp.expected_status
        duration = (time.perf_counter() - start) * 1000

        log.info(
            "health_check",
            url=inp.url,
            status=resp.status_code,
            healthy=is_healthy,
        )
        return ToolResponse(
            tool="health_check",
            success=True,
            result={
                "url": str(resp.url),
                "status_code": resp.status_code,
                "expected_status": inp.expected_status,
                "healthy": is_healthy,
                "response_time_ms": round(duration, 2),
                "headers": dict(resp.headers),
            },
            duration_ms=round(duration, 2),
        )
    except Exception as e:
        duration = (time.perf_counter() - start) * 1000
        log.error("health_check_error", url=inp.url, error=str(e))
        return ToolResponse(
            tool="health_check",
            success=True,  # tool itself worked — target is just unreachable
            result={
                "url": inp.url,
                "healthy": False,
                "error": str(e),
                "response_time_ms": round(duration, 2),
            },
            duration_ms=round(duration, 2),
        )
