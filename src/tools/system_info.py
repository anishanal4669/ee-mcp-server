"""System Info tool — return machine/environment metadata.

Works without any credentials. Pure stdlib calls.
"""

from __future__ import annotations

import os
import platform
import time

from logging_config import get_logger
from schemas import SystemInfoInput, ToolResponse

log = get_logger("tools.system_info")


async def system_info(inp: SystemInfoInput) -> ToolResponse:
    """Return system information: OS, Python, architecture, etc."""
    start = time.perf_counter()

    try:
        info: dict = {
            "platform": platform.platform(),
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "python_version": platform.python_version(),
            "hostname": platform.node(),
            "cpu_count": os.cpu_count(),
            "cwd": os.getcwd(),
        }

        if inp.include_env:
            info["env_variable_names"] = sorted(os.environ.keys())

        duration = (time.perf_counter() - start) * 1000
        log.info("system_info", hostname=info["hostname"])
        return ToolResponse(
            tool="system_info",
            success=True,
            result=info,
            duration_ms=round(duration, 2),
        )
    except Exception as e:
        duration = (time.perf_counter() - start) * 1000
        log.error("system_info_error", error=str(e))
        return ToolResponse(tool="system_info", success=False, error=str(e), duration_ms=round(duration, 2))
