"""Web Fetch tool — fetch and return content from a URL.

Works without any credentials. Uses httpx for async HTTP.
"""

from __future__ import annotations

import re
import time

import httpx

from logging_config import get_logger
from schemas import ToolResponse, WebFetchInput

log = get_logger("tools.web_fetch")


def _strip_html(html: str) -> str:
    """Minimal HTML-to-text: strip tags and collapse whitespace."""
    text = re.sub(r"<script[^>]*>.*?</script>", "", html, flags=re.S)
    text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


async def web_fetch(inp: WebFetchInput) -> ToolResponse:
    """Fetch a URL and return its content (HTML stripped to text)."""
    start = time.perf_counter()

    try:
        async with httpx.AsyncClient(timeout=inp.timeout_seconds, follow_redirects=True) as client:
            resp = await client.get(inp.url, headers={"User-Agent": "ee-mcp-server/0.1"})
            resp.raise_for_status()

        content_type = resp.headers.get("content-type", "")
        raw = resp.text

        # Strip HTML if it looks like HTML
        if "html" in content_type.lower():
            text = _strip_html(raw)
        else:
            text = raw

        # Truncate
        truncated = len(text) > inp.max_length
        text = text[: inp.max_length]

        duration = (time.perf_counter() - start) * 1000
        log.info("web_fetch", url=inp.url, status=resp.status_code, length=len(text))
        return ToolResponse(
            tool="web_fetch",
            success=True,
            result={
                "url": str(resp.url),
                "status_code": resp.status_code,
                "content_type": content_type,
                "content": text,
                "truncated": truncated,
                "length": len(text),
            },
            duration_ms=round(duration, 2),
        )
    except httpx.HTTPStatusError as e:
        duration = (time.perf_counter() - start) * 1000
        msg = f"HTTP {e.response.status_code}"
        log.warning("web_fetch_failed", url=inp.url, error=msg)
        return ToolResponse(tool="web_fetch", success=False, error=msg, duration_ms=round(duration, 2))
    except Exception as e:
        duration = (time.perf_counter() - start) * 1000
        log.error("web_fetch_error", url=inp.url, error=str(e))
        return ToolResponse(tool="web_fetch", success=False, error=str(e), duration_ms=round(duration, 2))
