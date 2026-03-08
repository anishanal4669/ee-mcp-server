"""Kubernetes tool — read-only kubectl get commands.

Fallback: if kubectl is not available or cluster unreachable, returns a clear error.
"""

from __future__ import annotations

import asyncio
import shutil
import time

from config import get_settings
from logging_config import get_logger
from schemas import KubectlGetInput, ToolResponse

log = get_logger("tools.kubectl")


async def kubectl_get(inp: KubectlGetInput) -> ToolResponse:
    """Run a read-only kubectl get command and return output."""
    start = time.perf_counter()

    # Pre-flight: check if kubectl exists
    if not shutil.which("kubectl"):
        duration = (time.perf_counter() - start) * 1000
        log.warning("kubectl_not_found")
        return ToolResponse(
            tool="kubectl_get",
            success=False,
            error="kubectl not found in PATH. Install kubectl to use this tool.",
            duration_ms=round(duration, 2),
        )

    # Build command — ONLY read-only 'get' operations
    cmd = ["kubectl", "get", inp.resource, "-n", inp.namespace, "-o", inp.output_format]
    if inp.label_selector:
        cmd.extend(["-l", inp.label_selector])

    settings = get_settings()
    env = None
    if settings.kubeconfig_path:
        import os

        env = {**os.environ, "KUBECONFIG": settings.kubeconfig_path}

    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env=env,
        )
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=30)

        stdout_str = stdout.decode("utf-8", errors="replace")
        stderr_str = stderr.decode("utf-8", errors="replace")

        duration = (time.perf_counter() - start) * 1000

        if proc.returncode != 0:
            log.warning("kubectl_get_failed", returncode=proc.returncode, stderr=stderr_str[:200])
            return ToolResponse(
                tool="kubectl_get",
                success=False,
                error=stderr_str[:2000],
                duration_ms=round(duration, 2),
            )

        # Try to parse JSON output
        result_data: dict
        if inp.output_format == "json":
            import json

            try:
                result_data = {"parsed": json.loads(stdout_str), "format": "json"}
            except json.JSONDecodeError:
                result_data = {"raw": stdout_str[:10_000], "format": "text"}
        else:
            result_data = {"raw": stdout_str[:10_000], "format": inp.output_format}

        result_data["namespace"] = inp.namespace
        result_data["resource"] = inp.resource

        log.info("kubectl_get", resource=inp.resource, namespace=inp.namespace)
        return ToolResponse(
            tool="kubectl_get",
            success=True,
            result=result_data,
            duration_ms=round(duration, 2),
        )
    except asyncio.TimeoutError:
        duration = (time.perf_counter() - start) * 1000
        log.error("kubectl_get_timeout")
        return ToolResponse(
            tool="kubectl_get",
            success=False,
            error="kubectl command timed out after 30s",
            duration_ms=round(duration, 2),
        )
    except Exception as e:
        duration = (time.perf_counter() - start) * 1000
        log.error("kubectl_get_error", error=str(e))
        return ToolResponse(tool="kubectl_get", success=False, error=str(e), duration_ms=round(duration, 2))
